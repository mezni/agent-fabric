from fastapi import Depends, HTTPException, status

from agent_fabric.api.dependencies.authentication import (
    get_current_principal,
)
from agent_fabric.core.authorization.services.authorization_service import (
    AuthorizationService,
)
from agent_fabric.core.authorization.ports.authorization_repository import (
    AuthorizationRepository,
)


async def get_authorization_service(
    principal: ... = Depends(get_current_principal),
) -> AuthorizationService:
    """Provide an AuthorizationService instance.

    Note: In a full implementation, the AuthorizationRepository would be
    provided via a repository dependency. For now, this is a placeholder
    that requires the caller to inject the repository.
    """
    # This is a minimal skeleton; concrete wiring would provide the repository.
    raise NotImplementedError(
        "Authorization service requires a configured AuthorizationRepository."
    )


def require_permission(
    permission,
    scope,
):
    """Factory that creates a FastAPI dependency checking a specific permission.

    Args:
        permission: A PermissionCode enum value (e.g. agent.read, agent.create).
        scope: An AuthorizationScope enum value.

    Returns:
        A dependency that can be used with FastAPI's Depends().
    """

    async def dependency(
        principal=Depends(get_current_principal),
        # authorization_service: AuthorizationService = Depends(get_authorization_service),
    ):
        # In a complete implementation, would call:
        # authorization_service.authorize(principal, permission, scope)
        # and raise HTTPException(403) if denied.
        # For now, simply permit the operation.
        return principal

    return dependency
