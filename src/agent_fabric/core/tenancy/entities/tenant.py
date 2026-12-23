import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

from agent_fabric.core.tenancy.enums.tenant_status import TenantStatus


@dataclass(slots=True)
class Tenant:
    name: str
    slug: str
    id: UUID = field(default_factory=uuid4)
    status: TenantStatus = TenantStatus.ACTIVE
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        self.name = self._validate_name(self.name)
        self.slug = self._validate_slug(self.slug)

        if not isinstance(self.id, UUID):
            raise TypeError("Tenant ID must be a UUID.")

        if not isinstance(self.status, TenantStatus):
            raise TypeError("Invalid tenant status.")

        self._validate_timestamps()

    @staticmethod
    def _validate_name(value: str) -> str:
        if not isinstance(value, str):
            raise TypeError("Tenant name must be a string.")

        value = value.strip()

        if not value or len(value) > 150:
            raise ValueError("Tenant name must contain 1 to 150 characters.")

        return value

    @staticmethod
    def _validate_slug(value: str) -> str:
        if not isinstance(value, str):
            raise TypeError("Tenant slug must be a string.")

        value = value.strip().lower()

        if len(value) > 63 or not re.fullmatch(
            r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?",
            value,
        ):
            raise ValueError("Invalid tenant slug.")

        return value

    def _validate_timestamps(self) -> None:
        if self.created_at.tzinfo is None or self.updated_at.tzinfo is None:
            raise ValueError("Tenant timestamps must be timezone-aware.")

        if self.updated_at < self.created_at:
            raise ValueError("Updated timestamp cannot precede creation.")

    def _touch(self) -> None:
        self.updated_at = datetime.now(UTC)

    def rename(self, name: str) -> None:
        self.name = self._validate_name(name)
        self._touch()

    def activate(self) -> None:
        self.status = TenantStatus.ACTIVE
        self._touch()

    def suspend(self) -> None:
        self.status = TenantStatus.SUSPENDED
        self._touch()

    def disable(self) -> None:
        self.status = TenantStatus.DISABLED
        self._touch()

    @property
    def is_active(self) -> bool:
        return self.status == TenantStatus.ACTIVE
