from typing import Protocol
from uuid import UUID

from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
)
from agent_fabric.core.tenancy.value_objects.tenant_context import TenantContext


class TenantContextProvider(Protocol):
    async def establish(
        self,
        *,
        principal: AuthenticatedPrincipal,
        tenant_id: UUID,
    ) -> TenantContext: ...
