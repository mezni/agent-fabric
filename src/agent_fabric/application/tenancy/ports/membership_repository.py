from typing import Protocol
from uuid import UUID

from agent_fabric.core.tenancy.entities.tenant_membership import (
    TenantMembership,
)


class MembershipRepository(Protocol):
    async def get_by_id(
        self,
        membership_id: UUID,
    ) -> TenantMembership | None: ...

    async def get_by_user_and_tenant(
        self,
        user_id: UUID,
        tenant_id: UUID,
    ) -> TenantMembership | None: ...

    async def list_by_user(
        self,
        user_id: UUID,
    ) -> list[TenantMembership]: ...

    async def list_by_tenant(
        self,
        tenant_id: UUID,
    ) -> list[TenantMembership]: ...

    async def add(self, membership: TenantMembership) -> None: ...

    async def update(self, membership: TenantMembership) -> None: ...
