from typing import Protocol
from uuid import UUID

from agent_fabric.core.tenancy.value_objects.tenant_context import (
    TenantContext,
)


class TenantScopedRepository(Protocol):
    async def get_by_id(
        self,
        entity_id: UUID,
        *,
        context: TenantContext,
    ): ...

    async def list(
        self,
        *,
        context: TenantContext,
        offset: int = 0,
        limit: int = 100,
    ): ...
