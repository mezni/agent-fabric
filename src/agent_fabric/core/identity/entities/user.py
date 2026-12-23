from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

from agent_fabric.core.identity.enums import UserStatus
from agent_fabric.core.identity.value_objects.email import Email


@dataclass(slots=True)
class User:
    """
    Internal human identity in Agent Fabric.
    """

    email: Email
    display_name: str
    id: UUID = field(default_factory=uuid4)
    status: UserStatus = UserStatus.PENDING
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        self.display_name = self.display_name.strip()

        if not self.display_name:
            raise ValueError("Display name cannot be empty")

        if len(self.display_name) > 150:
            raise ValueError("Display name cannot exceed 150 characters")

        if self.created_at.tzinfo is None or self.updated_at.tzinfo is None:
            raise ValueError("User timestamps must be timezone-aware")

    def activate(self) -> None:
        self.status = UserStatus.ACTIVE
        self._touch()

    def disable(self) -> None:
        self.status = UserStatus.DISABLED
        self._touch()

    def update_email(self, email: Email) -> None:
        self.email = email
        self._touch()

    def update_display_name(self, display_name: str) -> None:
        normalized = display_name.strip()

        if not normalized:
            raise ValueError("Display name cannot be empty")

        if len(normalized) > 150:
            raise ValueError("Display name cannot exceed 150 characters")

        self.display_name = normalized
        self._touch()

    def _touch(self) -> None:
        self.updated_at = datetime.now(UTC)
