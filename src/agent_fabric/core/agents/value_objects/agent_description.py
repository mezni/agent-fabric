from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from agent_fabric.core.agents.exceptions import InvalidAgentDescriptionError


@dataclass(frozen=True, slots=True)
class AgentDescription:
    """Value object for agent description.

    Rules:
    - Trims leading/trailing whitespace
    - Accepts empty descriptions (zero-length is valid)
    - Rejects descriptions over 2,000 characters (after trimming)
    - Is immutable
    """

    value: str

    # Class-level constant for max length
    MAX_LENGTH: ClassVar[int] = 2000

    def __post_init__(self) -> None:
        trimmed = self.value.strip()
        # Accept empty descriptions
        if len(trimmed) > self.MAX_LENGTH:
            raise InvalidAgentDescriptionError(
                f"Agent description cannot exceed {self.MAX_LENGTH} characters "
                f"(got {len(trimmed)})"
            )
        # Store trimmed value (empty string is valid)
        object.__setattr__(self, "value", trimmed)

    def __str__(self) -> str:
        return self.value

    def __repr__(self) -> str:
        return f"AgentDescription(value={self.value!r})"

    @classmethod
    def create(cls, description: str) -> "AgentDescription":
        """Factory method to create an AgentDescription, trimming and validating."""
        trimmed = description.strip()
        # Empty is valid
        if len(trimmed) > cls.MAX_LENGTH:
            raise InvalidAgentDescriptionError(
                f"Agent description cannot exceed {cls.MAX_LENGTH} characters "
                f"(got {len(trimmed)})"
            )
        return cls(value=trimmed)

    @property
    def is_empty(self) -> bool:
        """Check if the description is empty (after trimming)."""
        return len(self.value) == 0

    @property
    def length(self) -> int:
        """Return the length of the trimmed description."""
        return len(self.value)
