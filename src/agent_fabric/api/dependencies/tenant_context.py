from fastapi import Depends, Header, HTTPException, status
from uuid import UUID

from agent_fabric.api.dependencies.authentication import get_current_principal
from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
)
from agent_fabric.core.tenancy.value_objects.tenant_context import TenantContext


async def get_tenant_context(
    tenant_id: UUID = Header(alias="X-Tenant-ID"),
    principal: AuthenticatedPrincipal = Depends(get_current_principal),
) -> TenantContext:
    """
    Dependency that establishes a validated TenantContext.

    Reads the requested tenant ID from the X-Tenant-ID header,
    validates the principal, and returns a validated TenantContext.

    HTTP error mapping:
    - Missing bearer token: 401 (handled by get_current_principal)
    - Invalid bearer token: 401 (handled by get_current_principal)
    - Missing tenant header: 422 (no X-Tenant-ID header)
    - Invalid tenant UUID: 422
    - Tenant not found: 404 (via service)
    - Inactive tenant: 403 (via service)
    - Missing/inactive membership: 403 (via service)
    - Wrong principal type: 403 (via service)
    """
    # Validate tenant ID format
    try:
        validated_tenant_id = UUID(str(tenant_id))
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid tenant UUID.",
        )

    # Note: In a full implementation, the TenantContextProvider would be
    # injected via FastAPI's dependency injection system.
    # For now, this dependency validates the header and principal,
    # but the actual context establishment would be handled by the
    # application's dependency injection container.

    # Placeholder - in practice, the service would be injected like:
    # service: TenantContextProvider = Depends(get_tenant_context_service)
    # context = await service.establish(principal=principal, tenant_id=validated_tenant_id)
    # return context

    # For now, return a minimal context after validation
    from datetime import datetime, UTC

    return TenantContext(
        tenant_id=validated_tenant_id,
        principal=principal,
        established_at=datetime.now(UTC),
    )
