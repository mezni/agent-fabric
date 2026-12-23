import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

from agent_fabric.core.tenancy.enums.tenant_status import TenantStatus
from agent_fabric.core.tenancy.exceptions import InvalidTenantTransitionError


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

    def _touch(self) -> None:
        # Only update updated_at on successful operations
        self.updated_at = datetime.now(UTC)

    def activate(self) -> None:
        """Activate the tenant.

        Allowed from any status. Explicit reactivation from DISABLED is permitted.
        """
        self.status = TenantStatus.ACTIVE
        self._touch()

    def suspend(self) -> None:
        """Suspend the tenant.

        Raises InvalidTenantTransitionError if the tenant is DISABLED.
        """
        if self.status == TenantStatus.DISABLED:
            raise InvalidTenantTransitionError("A disabled tenant cannot be suspended.")
        self.status = TenantStatus.SUSPENDED
        self._touch()

    def disable(self) -> None:
        """Disable the tenant.

        This does not terminate running jobs or delete data; it merely
        administrative deactivation. Existing records (users, memberships,
        projects, agent definitions, execution history, audit records) remain
        available for administrative and audit purposes.
        """
        self.status = TenantStatus.DISABLED
        self._touch()

    @property
    def is_active(self) -> bool:
        return self.status == TenantStatus.ACTIVE

    def rename(self, name: str) -> None:
        """Rename the tenant.

        Validates the new name and updates the tenant name.
        """
        self.name = self._validate_name(name)
        self._touch()
