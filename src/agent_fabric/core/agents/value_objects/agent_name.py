from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

from agent_fabric.core.agents.exceptions import InvalidAgentNameError


@dataclass(frozen=True, slots=True)
class AgentName:
    """Value object for agent name.

    Rules:
    - Trims leading/trailing whitespace
    - Rejects empty names (after trimming)
    - Rejects names over 150 characters (after trimming)
    - Is immutable
    """

    value: str

    # Class-level constant for max length
    MAX_LENGTH: ClassVar[int] = 150

    def __post_init__(self) -> None:
        trimmed = self.value.strip()
        if not trimmed:
            raise InvalidAgentNameError(
                "Agent name cannot be empty after trimming whitespace"
            )
        if len(trimmed) > self.MAX_LENGTH:
            raise InvalidAgentNameError(
                f"Agent name cannot exceed {self.MAX_LENGTH} characters "
                f"(got {len(trimmed)})"
            )
        # Store trimmed value
        object.__setattr__(self, "value", trimmed)

    def __str__(self) -> str:
        return self.value

    def __len__(self) -> int:
        return len(self.value)

    def __repr__(self) -> str:
        return f"AgentName(value={self.value!r})"

    @classmethod
    def create(cls, name: str) -> "AgentName":
        """Factory method to create an AgentName, trimming and validating."""
        trimmed = name.strip()
        if not trimmed:
            raise InvalidAgentNameError(
                "Agent name cannot be empty after trimming whitespace"
            )
        if len(trimmed) > cls.MAX_LENGTH:
            raise InvalidAgentNameError(
                f"Agent name cannot exceed {cls.MAX_LENGTH} characters "
                f"(got {len(trimmed)})"
            )
        return cls(value=trimmed)

    @property
    def length(self) -> int:
        """Return the length of the trimmed name."""
        return len(self.value)
