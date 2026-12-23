from typing import Protocol
from uuid import UUID

from agent_fabric.core.tenancy.entities.tenant import Tenant


class TenantRepository(Protocol):
    async def get_by_id(self, tenant_id: UUID) -> Tenant | None: ...

    async def get_by_slug(self, slug: str) -> Tenant | None: ...

    async def add(self, tenant: Tenant) -> None: ...

    async def update(self, tenant: Tenant) -> None: ...

    async def list(
        self,
        *,
        offset: int = 0,
        limit: int = 100,
    ) -> list[Tenant]: ...
