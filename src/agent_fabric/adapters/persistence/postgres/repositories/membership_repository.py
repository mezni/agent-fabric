from uuid import UUID

from sqlalchemy import select

from agent_fabric.adapters.persistence.postgres.base import Base
from agent_fabric.adapters.persistence.postgres.models import (
    TenantMembershipModel,
    UserModel,
    TenantModel,
)
from agent_fabric.core.tenancy.entities.tenant_membership import TenantMembership
from agent_fabric.core.tenancy.enums.membership_status import MembershipStatus
from agent_fabric.core.tenancy.exceptions import (
    InvalidMembershipTransitionError,
    TenantNotFoundError,
    TenantAlreadyExistsError,
)


class PostgresMembershipRepository:
    """
    PostgreSQL implementation of the Membership repository.

    This class belongs to the infrastructure layer. Application services
    should depend on the repository port, not this implementation.
    """

    def __init__(self, session) -> None:
        self.session = session

    async def get_by_id(self, membership_id: UUID) -> TenantMembership | None:
        """Retrieve by membership ID."""
        from sqlalchemy.orm import selectinload

        statement = select(TenantMembershipModel).where(
            TenantMembershipModel.id == membership_id
        )
        result = await self.session.scalar(statement)
        if result is None:
            return None
        return self._to_domain(result)

    async def get_by_user_and_tenant(
        self, user_id: UUID, tenant_id: UUID
    ) -> TenantMembership | None:
        """Retrieve by user and tenant."""
        statement = select(TenantMembershipModel).where(
            TenantMembershipModel.tenant_id == tenant_id,
            TenantMembershipModel.user_id == user_id,
        )
        result = await self.session.scalar(statement)
        if result is None:
            return None
        return self._to_domain(result)

    async def list_by_user(self, user_id: UUID) -> list[TenantMembership]:
        """List memberships by user."""
        statement = (
            select(TenantMembershipModel)
            .where(TenantMembershipModel.user_id == user_id)
            .order_by(TenantMembershipModel.joined_at.asc())
        )
        result = await self.session.scalars(statement)
        return [self._to_domain(t) for t in result.all()]

    async def list_by_tenant(self, tenant_id: UUID) -> list[TenantMembership]:
        """List memberships by tenant."""
        statement = (
            select(TenantMembershipModel)
            .where(TenantMembershipModel.tenant_id == tenant_id)
            .order_by(TenantMembershipModel.joined_at.asc())
        )
        result = await self.session.scalars(statement)
        return [self._to_domain(t) for t in result.all()]

    async def add(self, membership: TenantMembership) -> None:
        """Insert membership."""
        # Check for duplicate (unique constraint will enforce this)
        existing = await self.get_by_user_and_tenant(
            membership.user_id, membership.tenant_id
        )
        if existing is not None:
            raise Exception("Membership already exists")

        orm_membership = self._to_orm(membership)
        self.session.add(orm_membership)

    async def update(self, membership: TenantMembership) -> None:
        """Update existing membership."""
        existing = await self.get_by_id(membership.id)
        if existing is None:
            return

        # Use domain methods for status changes
        if membership.status != existing.status:
            # Validate transition via domain method
            if (
                membership.status == MembershipStatus.ACTIVE
                and existing.status == MembershipStatus.REVOKED
            ):
                raise InvalidMembershipTransitionError(
                    "Cannot reactivate a revoked membership"
                )
            if (
                membership.status == MembershipStatus.SUSPENDED
                and existing.status == MembershipStatus.REVOKED
            ):
                raise InvalidMembershipTransitionError(
                    "Cannot suspend a revoked membership"
                )

        existing.status = membership.status.value
        existing.updated_at = membership.updated_at

    def _to_domain(self, orm_membership: TenantMembershipModel) -> TenantMembership:
        """Map ORM record to domain entity explicitly."""
        return TenantMembership(
            id=orm_membership.id,
            tenant_id=orm_membership.tenant_id,
            user_id=orm_membership.user_id,
            status=MembershipStatus(orm_membership.status),
            joined_at=orm_membership.joined_at,
            updated_at=orm_membership.updated_at,
        )

    def _to_orm(self, membership: TenantMembership) -> TenantMembershipModel:
        """Map domain entity to ORM record explicitly."""
        return TenantMembershipModel(
            id=membership.id,
            tenant_id=membership.tenant_id,
            user_id=membership.user_id,
            status=membership.status.value,
            joined_at=membership.joined_at,
            updated_at=membership.updated_at,
        )
