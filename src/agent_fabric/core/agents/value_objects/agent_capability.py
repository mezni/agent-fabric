from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import ClassVar

from agent_fabric.core.agents.exceptions import InvalidAgentCapabilityError


@dataclass(frozen=True, slots=True)
class AgentCapability:
    """Value object for agent capability.

    Rules:
    - Normalizes case (lowercase)
    - Accepts namespaced capabilities (e.g., "github.pull_request.read")
    - Rejects invalid formats (must match namespace.name pattern)
    - Enforces maximum length
    """

    value: str

    # Class-level constants
    MAX_LENGTH: ClassVar[int] = 200
    CAPABILITY_PATTERN: ClassVar[str] = r"^[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*)*$"

    def __post_init__(self) -> None:
        # Normalize to lowercase
        cap = self.value.lower()

        # Reject empty capabilities
        if not cap:
            raise InvalidAgentCapabilityError("Agent capability cannot be empty")

        # Enforce maximum length
        if len(cap) > self.MAX_LENGTH:
            raise InvalidAgentCapabilityError(
                f"Agent capability cannot exceed {self.MAX_LENGTH} characters "
                f"(got {len(cap)})"
            )

        # Validate pattern: namespaced (e.g., "github.pull_request.read")
        # Format: starts with lowercase letter, followed by lowercase/digits,
        # can have multiple segments separated by dots
        if not re.match(self.CAPABILITY_PATTERN, cap):
            raise InvalidAgentCapabilityError(
                f"Agent capability has invalid format. "
                f"Valid format: namespaced names like 'github.pull_request.read', "
                f"matching pattern: {self.CAPABILITY_PATTERN}"
            )

        # Store normalized value
        object.__setattr__(self, "value", cap)

    def __str__(self) -> str:
        return self.value

    def __repr__(self) -> str:
        return f"AgentCapability(value={self.value!r})"

    @classmethod
    def create(cls, capability: str) -> "AgentCapability":
        """Factory method to create an AgentCapability, normalizing and validating."""
        cap = capability.lower()
        if not cap:
            raise InvalidAgentCapabilityError("Agent capability cannot be empty")
        if len(cap) > cls.MAX_LENGTH:
            raise InvalidAgentCapabilityError(
                f"Agent capability cannot exceed {cls.MAX_LENGTH} characters "
                f"(got {len(cap)})"
            )
        if not re.match(cls.CAPABILITY_PATTERN, cap):
            raise InvalidAgentCapabilityError(
                f"Agent capability has invalid format. "
                f"Valid format: namespaced names like 'github.pull_request.read', "
                f"matching pattern: {cls.CAPABILITY_PATTERN}"
            )
        return cls(value=cap)

    @property
    def namespace(self) -> str | None:
        """Return the namespace portion of the capability, or None if flat."""
        if "." in self.value:
            return self.value.rsplit(".", 1)[0]
        return None

    @property
    def name(self) -> str | None:
        """Return the capability name portion, or None if namespaced."""
        if "." in self.value:
            return self.value.split(".", 1)[1]
        return self.value

    @property
    def length(self) -> int:
        """Return the length of the normalized capability."""
        return len(self.value)
