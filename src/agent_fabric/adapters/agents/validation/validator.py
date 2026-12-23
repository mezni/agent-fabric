from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from pydantic import ValidationError

from agent_fabric.adapters.agents.validation.agent_config_schema import (
    AgentConfigDocument,
)
from agent_fabric.application.agents.ports.agent_config_validator import (
    AgentConfigValidationError,
)


class PydanticAgentConfigValidator:
    """Pydantic implementation of the Agent configuration validator port.

    Validates agent configuration dictionaries against the AgentConfigDocument schema,
    ensuring structural correctness and security rules such as:
    - approval_required capabilities must be declared in capabilities.tools
    - Required fields are present
    - String constraints are enforced
    - No extra fields are allowed

    The validator is orchestration-engine independent - it only validates the
    agent definition configuration, not execution logic.
    """

    def validate(self, config: Mapping[str, Any]) -> Mapping[str, Any]:
        """Validate an agent configuration dict and return the normalized form.

        Args:
            config: Raw configuration dictionary, typically from YAML/JSON loading.

        Returns:
            Normalized configuration dict ready for use by the runtime.

        Raises:
            AgentConfigValidationError: If the configuration fails schema validation.
        """
        try:
            document = AgentConfigDocument.model_validate(config)
        except ValidationError as exc:
            issues = tuple(
                f"{'.'.join(str(part) for part in error['loc'])}: {error['msg']}"
                for error in exc.errors(
                    include_input=False,
                    include_context=False,
                    include_url=False,
                )
            )

            raise AgentConfigValidationError(issues) from exc

        return document.model_dump(mode="json")
