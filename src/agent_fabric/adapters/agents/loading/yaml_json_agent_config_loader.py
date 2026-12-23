import json
from typing import Any

import yaml
from yaml.constructor import ConstructorError
from yaml.nodes import MappingNode

from agent_fabric.application.agents.ports.agent_config_loader import (
    AgentConfigFormat,
)


MAX_CONFIG_BYTES = 256 * 1024


class AgentConfigLoadingError(ValueError):
    """Raised when an agent configuration cannot be safely loaded."""


class UniqueKeySafeLoader(yaml.SafeLoader):
    """Safe YAML loader that rejects duplicate mapping keys."""

    def construct_mapping(
        self,
        node: MappingNode,
        deep: bool = False,
    ) -> dict[str, Any]:
        if not isinstance(node, MappingNode):
            raise ConstructorError(
                None,
                None,
                "Expected a YAML mapping",
                node.start_mark,
            )

        self.flatten_mapping(node)
        mapping: dict[str, Any] = {}

        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)

            if not isinstance(key, str):
                raise ConstructorError(
                    "while constructing a mapping",
                    node.start_mark,
                    "Configuration mapping keys must be strings",
                    key_node.start_mark,
                )

            if key in mapping:
                raise ConstructorError(
                    "while constructing a mapping",
                    node.start_mark,
                    f"Duplicate configuration key: {key}",
                    key_node.start_mark,
                )

            mapping[key] = self.construct_object(value_node, deep=deep)

        return mapping


class YAMLJSONAgentConfigLoader:
    def __init__(self, validator: Any) -> None:
        self._validator = validator

    def load(
        self,
        content: bytes,
        config_format: AgentConfigFormat,
    ) -> dict[str, Any]:
        if not content:
            raise AgentConfigLoadingError("Configuration is empty")

        if len(content) > MAX_CONFIG_BYTES:
            raise AgentConfigLoadingError("Configuration exceeds size limit")

        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise AgentConfigLoadingError(
                "Configuration must be UTF-8 encoded"
            ) from exc

        try:
            if config_format == AgentConfigFormat.JSON:
                parsed = self._parse_json(text)
            elif config_format == AgentConfigFormat.YAML:
                parsed = self._parse_yaml(text)
            else:
                raise AgentConfigLoadingError("Unsupported configuration format")
        except AgentConfigLoadingError:
            raise
        except (ValueError, yaml.YAMLError) as exc:
            raise AgentConfigLoadingError("Configuration syntax is invalid") from exc

        if not isinstance(parsed, dict):
            raise AgentConfigLoadingError("Configuration root must be an object")

        try:
            return self._validator.validate(parsed)
        except Exception as exc:
            # Do not expose raw configuration values in error messages.
            raise AgentConfigLoadingError(
                "Configuration does not match the Agent Fabric schema"
            ) from exc

    @staticmethod
    def _parse_json(text: str) -> dict[str, Any]:
        def reject_duplicate_keys(
            pairs: list[tuple[str, Any]],
        ) -> dict[str, Any]:
            result: dict[str, Any] = {}

            for key, value in pairs:
                if key in result:
                    raise AgentConfigLoadingError("JSON contains duplicate keys")
                result[key] = value

            return result

        def reject_nonstandard_constant(value: str) -> None:
            raise AgentConfigLoadingError("JSON contains a non-standard numeric value")

        return json.loads(
            text,
            object_pairs_hook=reject_duplicate_keys,
            parse_constant=reject_nonstandard_constant,
        )

    @staticmethod
    def _parse_yaml(text: str) -> dict[str, Any]:
        # Reject aliases and anchors to prevent alias-expansion abuse
        # and keep configuration documents simple and predictable.
        for token in yaml.scan(text):
            if isinstance(
                token,
                (yaml.tokens.AnchorToken, yaml.tokens.AliasToken),
            ):
                raise AgentConfigLoadingError(
                    "YAML anchors and aliases are not supported"
                )

        documents = list(yaml.load_all(text, Loader=UniqueKeySafeLoader))

        if len(documents) != 1:
            raise AgentConfigLoadingError("YAML must contain exactly one document")

        return documents[0]

    def export(
        self,
        configuration: dict[str, Any],
        config_format: AgentConfigFormat,
    ) -> str:
        # Validate before export. Export must never serialize arbitrary data.
        normalized = self._validator.validate(configuration)

        if config_format == AgentConfigFormat.JSON:
            return json.dumps(
                normalized,
                ensure_ascii=False,
                indent=2,
                allow_nan=False,
            )

        if config_format == AgentConfigFormat.YAML:
            return yaml.safe_dump(
                normalized,
                allow_unicode=True,
                sort_keys=False,
                default_flow_style=False,
            )

        raise AgentConfigLoadingError("Unsupported configuration format")
