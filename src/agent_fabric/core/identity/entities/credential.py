from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

from agent_fabric.core.identity.value_objects.password_hash import PasswordHash


@dataclass(slots=True)
class Credential:
    user_id: UUID
    password_hash: PasswordHash
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        if not isinstance(self.user_id, UUID):
            raise TypeError("user_id must be a UUID.")

        if not isinstance(self.password_hash, PasswordHash):
            raise TypeError("password_hash must be a PasswordHash.")

        if self.created_at.tzinfo is None or self.updated_at.tzinfo is None:
            raise ValueError("Credential timestamps must be timezone-aware.")

        if self.updated_at < self.created_at:
            raise ValueError("updated_at cannot be earlier than created_at.")

    def change_password(self, new_password_hash: PasswordHash) -> None:
        if not isinstance(new_password_hash, PasswordHash):
            raise TypeError("new_password_hash must be a PasswordHash.")

        self.password_hash = new_password_hash
        self.updated_at = datetime.now(UTC)
