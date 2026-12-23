from fastapi import APIRouter, Depends

from agent_fabric.api.dependencies.authentication import (
    get_current_principal,
)
from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.get("/me")
async def get_authenticated_identity(
    principal: AuthenticatedPrincipal = Depends(get_current_principal),
) -> dict[str, str]:
    return {
        "principal_id": str(principal.principal_id),
        "principal_type": principal.principal_type.value,
    }
