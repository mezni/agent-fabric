from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import ClassVar

from agent_fabric.core.agents.exceptions import InvalidAgentSlugError


@dataclass(frozen=True, slots=True)
class AgentSlug:
    """Value object for agent slug.

    Rules:
    - Normalizes case to lowercase
    - Trims leading/trailing whitespace
    - Accepts valid slugs: lowercase alphanumeric, hyphens, no leading/trailing hyphens
    - Rejects invalid characters (anything other than [a-z0-9-])
    - Rejects leading/trailing hyphens
    - Enforces maximum length (typically 120 chars)
    """

    value: str

    # Class-level constants
    MAX_LENGTH: ClassVar[int] = 120
    SLUG_PATTERN: ClassVar[str] = r"^[a-z0-9]([a-z0-9-]*[a-z0-9])?$"

    def __post_init__(self) -> None:
        # Trim whitespace and normalize to lowercase
        slug = self.value.strip().lower()

        # Reject empty slugs
        if not slug:
            raise InvalidAgentSlugError(
                "Agent slug cannot be empty after trimming and lowercasing"
            )

        # Reject leading/trailing hyphens (already handled by pattern,
        # but explicit check for clarity)
        if slug.startswith("-") or slug.endswith("-"):
            raise InvalidAgentSlugError(
                "Agent slug cannot have leading or trailing hyphens"
            )

        # Validate pattern: only lowercase alphanumeric and hyphens,
        # no leading/trailing hyphens
        if not re.match(self.SLUG_PATTERN, slug):
            raise InvalidAgentSlugError(
                f"Agent slug contains invalid characters. "
                f"Valid pattern: {self.SLUG_PATTERN}"
            )

        # Enforce maximum length
        if len(slug) > self.MAX_LENGTH:
            raise InvalidAgentSlugError(
                f"Agent slug cannot exceed {self.MAX_LENGTH} characters "
                f"(got {len(slug)})"
            )

        # Store normalized value
        object.__setattr__(self, "value", slug)

    def __str__(self) -> str:
        return self.value

    def __repr__(self) -> str:
        return f"AgentSlug(value={self.value!r})"

    @classmethod
    def create(cls, slug: str) -> "AgentSlug":
        """Factory method to create an AgentSlug, normalizing and validating."""
        trimmed = slug.strip().lower()
        if not trimmed:
            raise InvalidAgentSlugError(
                "Agent slug cannot be empty after trimming and lowercasing"
            )
        if len(trimmed) > cls.MAX_LENGTH:
            raise InvalidAgentSlugError(
                f"Agent slug cannot exceed {cls.MAX_LENGTH} characters "
                f"(got {len(trimmed)})"
            )
        if trimmed.startswith("-") or trimmed.endswith("-"):
            raise InvalidAgentSlugError(
                "Agent slug cannot have leading or trailing hyphens"
            )
        if not re.match(cls.SLUG_PATTERN, trimmed):
            raise InvalidAgentSlugError(
                f"Agent slug contains invalid characters. "
                f"Valid pattern: {cls.SLUG_PATTERN}"
            )
        return cls(value=trimmed)

    @property
    def length(self) -> int:
        """Return the length of the normalized slug."""
        return len(self.value)

    def is_valid_pattern(self) -> bool:
        """Check if the slug matches the valid pattern."""
        import re

        return bool(re.match(self.SLUG_PATTERN, self.value))
