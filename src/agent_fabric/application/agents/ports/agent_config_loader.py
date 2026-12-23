from enum import StrEnum
from typing import Any, Protocol


class AgentConfigFormat(StrEnum):
    YAML = "yaml"
    JSON = "json"


class AgentConfigLoader(Protocol):
    def load(
        self,
        content: bytes,
        config_format: AgentConfigFormat,
    ) -> dict[str, Any]: ...

    def export(
        self,
        configuration: dict[str, Any],
        config_format: AgentConfigFormat,
    ) -> str: ...
