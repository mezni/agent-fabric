from agent_fabric.core.tenancy.entities.tenant_membership import TenantMembership
from uuid import UUID
from agent_fabric.core.tenancy.enums.membership_status import MembershipStatus
from agent_fabric.core.tenancy.exceptions import (
    InvalidMembershipTransitionError,
    TenantNotFoundError,
    TenantAlreadyExistsError,
)
from agent_fabric.core.tenancy.entities.tenant import Tenant


class MembershipService:
    """
    Application service for membership management.

    Uses Unit of Work pattern for transaction boundaries.
    Depends on repository ports and domain entities only.
    """

    def __init__(
        self,
        membership_repository,
        tenant_repository,
        user_repository,
        unit_of_work,
    ) -> None:
        self._membership_repository = membership_repository
        self._tenant_repository = tenant_repository
        self._user_repository = user_repository
        self._unit_of_work = unit_of_work

    async def add_member(self, *, tenant_id: UUID, user_id: UUID) -> TenantMembership:
        """
        Add a user as a member of a tenant.

        Business rules:
        1. Verify that the tenant exists.
        2. Verify that the tenant is ACTIVE.
        3. Verify that the IAM user exists.
        4. Reject an existing membership.
        5. Create the membership.
        6. Persist it.
        7. Commit through the Unit of Work.

        For the MVP, a new membership can start as ACTIVE because the service
        operation represents an administrative grant. Invitation workflows and
        acceptance are deferred.
        """
        # 1. Verify that the tenant exists
        tenant = await self._tenant_repository.get_by_id(tenant_id)
        if tenant is None:
            raise TenantNotFoundError(f"Tenant with id '{tenant_id}' not found.")

        # 2. Verify that the tenant is ACTIVE
        if tenant.status != MembershipStatus.ACTIVE:
            raise Exception(f"Cannot add member to tenant with status {tenant.status}")

        # 3. Verify that the IAM user exists
        user = await self._user_repository.get_by_id(user_id)
        if user is None:
            raise Exception(f"User with id '{user_id}' not found.")

        # 4. Reject an existing membership
        existing = await self._membership_repository.get_by_user_and_tenant(
            user_id, tenant_id
        )
        if existing is not None:
            raise Exception("Membership already exists.")

        # 5. Create the membership
        membership = TenantMembership(
            tenant_id=tenant_id,
            user_id=user_id,
            status=MembershipStatus.ACTIVE,
        )

        # 6. Persist it
        await self._membership_repository.add(membership)

        # 7. Commit through the Unit of Work
        async with self._unit_of_work:
            await self._unit_of_work.commit()

        return membership

    async def get_membership(self, membership_id: UUID) -> TenantMembership:
        """Retrieve a membership by ID."""
        membership = await self._membership_repository.get_by_id(membership_id)
        if membership is None:
            raise TenantNotFoundError(
                f"Membership with id '{membership_id}' not found."
            )
        return membership

    async def list_user_memberships(self, user_id: UUID) -> list[TenantMembership]:
        """List memberships for a user."""
        return await self._membership_repository.list_by_user(user_id)

    async def list_tenant_memberships(self, tenant_id: UUID) -> list[TenantMembership]:
        """List memberships for a tenant."""
        return await self._membership_repository.list_by_tenant(tenant_id)

    async def activate_membership(self, membership_id: UUID) -> TenantMembership:
        """Activate a membership."""
        membership = await self._membership_repository.get_by_id(membership_id)
        if membership is None:
            raise TenantNotFoundError(
                f"Membership with id '{membership_id}' not found."
            )

        # Use domain method
        if membership.status == MembershipStatus.REVOKED:
            raise InvalidMembershipTransitionError(
                "A revoked membership cannot be reactivated."
            )

        membership.activate()

        # Persist the change
        await self._membership_repository.update(membership)

        # Commit through the Unit of Work
        async with self._unit_of_work:
            await self._unit_of_work.commit()

        return membership

    async def suspend_membership(self, membership_id: UUID) -> TenantMembership:
        """Suspend a membership."""
        membership = await self._membership_repository.get_by_id(membership_id)
        if membership is None:
            raise TenantNotFoundError(
                f"Membership with id '{membership_id}' not found."
            )

        # Use domain method
        if membership.status == MembershipStatus.REVOKED:
            raise InvalidMembershipTransitionError(
                "A revoked membership cannot be suspended."
            )

        membership.suspend()

        # Persist the change
        await self._membership_repository.update(membership)

        # Commit through the Unit of Work
        async with self._unit_of_work:
            await self._unit_of_work.commit()

        return membership

    async def revoke_membership(self, membership_id: UUID) -> TenantMembership:
        """Revoke a membership."""
        membership = await self._membership_repository.get_by_id(membership_id)
        if membership is None:
            raise TenantNotFoundError(
                f"Membership with id '{membership_id}' not found."
            )

        # Use domain method
        membership.revoke()

        # Persist the change
        await self._membership_repository.update(membership)

        # Commit through the Unit of Work
        async with self._unit_of_work:
            await self._unit_of_work.commit()

        return membership
