from typing import Annotated
from uuid import UUID

from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from agent_fabric.api.auth_dependencies import CurrentTenantPrincipal
from agent_fabric.api.dependencies import DatabaseSession
from agent_fabric.authorization.context import AuthorizationContext, ResourceContext
from agent_fabric.authorization.service import AuthorizationService
from agent_fabric.security.principal import TenantPrincipal


def require_permission(permission_key: str):
    """Build a FastAPI dependency that denies unless the policy engine permits."""
    async def dependency(
        tenant: Annotated[TenantPrincipal, Depends(CurrentTenantPrincipal)],
        session: DatabaseSession,
    ) -> TenantPrincipal:
        context = AuthorizationContext(client_id=tenant.client_id)
        resource = ResourceContext(
            resource_type="tenant",
            client_id=tenant.client_id,
        )
        decision = await AuthorizationService(session).authorize(
            membership_id=tenant.membership.id,
            permission_key=permission_key,
            context=context,
            resource=resource,
        )
        if not decision.allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"code": "permission_denied", "permission": permission_key},
            )
        return tenant
    return dependency
