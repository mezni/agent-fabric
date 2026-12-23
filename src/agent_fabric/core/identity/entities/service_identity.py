from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

from agent_fabric.core.identity.enums import ServiceIdentityStatus


@dataclass(slots=True)
class ServiceIdentity:
    """
    Non-human identity used by integrations and automation.

    Credentials and secret values are deliberately not stored
    in this entity.
    """

    name: str
    id: UUID = field(default_factory=uuid4)
    status: ServiceIdentityStatus = ServiceIdentityStatus.ACTIVE
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        self.name = self.name.strip()

        if not self.name:
            raise ValueError("Service identity name cannot be empty")

        if len(self.name) > 150:
            raise ValueError("Service identity name cannot exceed 150 characters")

        if self.created_at.tzinfo is None or self.updated_at.tzinfo is None:
            raise ValueError("Service identity timestamps must be timezone-aware")

    def activate(self) -> None:
        self.status = ServiceIdentityStatus.ACTIVE
        self._touch()

    def disable(self) -> None:
        self.status = ServiceIdentityStatus.DISABLED
        self._touch()

    def rename(self, name: str) -> None:
        normalized = name.strip()

        if not normalized:
            raise ValueError("Service identity name cannot be empty")

        if len(normalized) > 150:
            raise ValueError("Service identity name cannot exceed 150 characters")

        self.name = normalized
        self._touch()

    def _touch(self) -> None:
        self.updated_at = datetime.now(UTC)
