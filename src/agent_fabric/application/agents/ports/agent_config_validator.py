from collections.abc import Mapping
from typing import Protocol


class AgentConfigValidationError(Exception):
    """Raised when an agent configuration violates its schema."""

    def __init__(self, issues: tuple[str, ...]) -> None:
        self.issues = issues
        super().__init__("Agent configuration validation failed.")


class AgentConfigValidator(Protocol):
    """Application port for validating agent configuration documents."""

    def validate(
        self,
        config: Mapping[str, object],
    ) -> Mapping[str, object]:
        """Validate and return a normalized configuration."""
        ...
