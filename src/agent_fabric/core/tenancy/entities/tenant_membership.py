from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

from agent_fabric.core.tenancy.enums.membership_status import MembershipStatus
from agent_fabric.core.tenancy.exceptions import InvalidMembershipTransitionError


@dataclass(slots=True)
class TenantMembership:
    tenant_id: UUID
    user_id: UUID
    id: UUID = field(default_factory=uuid4)
    status: MembershipStatus = MembershipStatus.ACTIVE
    joined_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        if not isinstance(self.tenant_id, UUID):
            raise TypeError("Tenant ID must be a UUID.")

        if not isinstance(self.user_id, UUID):
            raise TypeError("User ID must be a UUID.")

        if self.tenant_id == self.user_id:
            raise ValueError("Tenant ID and user ID must be different.")

        if not isinstance(self.id, UUID):
            raise TypeError("Membership ID must be a UUID.")

        if not isinstance(self.status, MembershipStatus):
            raise TypeError("Invalid membership status.")

        if self.joined_at.tzinfo is None or self.updated_at.tzinfo is None:
            raise ValueError("Membership timestamps must be timezone-aware.")

        if self.updated_at < self.joined_at:
            raise ValueError("Updated timestamp cannot precede joined timestamp.")

    def _touch(self) -> None:
        self.updated_at = datetime.now(UTC)

    def activate(self) -> None:
        if self.status == MembershipStatus.REVOKED:
            raise InvalidMembershipTransitionError(
                "A revoked membership cannot be reactivated."
            )

        self.status = MembershipStatus.ACTIVE
        self._touch()

    def suspend(self) -> None:
        if self.status == MembershipStatus.REVOKED:
            raise InvalidMembershipTransitionError(
                "A revoked membership cannot be suspended."
            )

        self.status = MembershipStatus.SUSPENDED
        self._touch()

    def revoke(self) -> None:
        self.status = MembershipStatus.REVOKED
        self._touch()

    @property
    def is_active(self) -> bool:
        return self.status == MembershipStatus.ACTIVE
