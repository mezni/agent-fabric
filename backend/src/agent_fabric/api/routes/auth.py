from fastapi import APIRouter

from agent_fabric.api.auth_dependencies import CurrentPrincipal, CurrentTenantPrincipal

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.get("/me", summary="Get authenticated identity")
async def get_me(principal: CurrentPrincipal) -> dict[str, object]:
    return {
        "user_id": str(principal.user.id),
        "email": principal.user.email,
        "display_name": principal.user.display_name,
        "identity_provider": principal.user.identity_provider,
    }


@router.get("/tenant", summary="Resolve and verify active tenant membership")
async def get_tenant_context(tenant: CurrentTenantPrincipal) -> dict[str, str]:
    return {
        "user_id": str(tenant.principal.user.id),
        "client_id": str(tenant.client_id),
        "membership_id": str(tenant.membership.id),
        "membership_status": tenant.membership.status,
    }
