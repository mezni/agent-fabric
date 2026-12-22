from typing import Annotated
from uuid import UUID

from fastapi import Depends, Header, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from agent_fabric.api.dependencies import DatabaseSession
from agent_fabric.core.config import get_settings
from agent_fabric.domain.repositories.identity_repository import IdentityRepository
from agent_fabric.security.oidc import AuthenticationError, OIDCConfigurationError
from agent_fabric.security.principal import AuthenticatedPrincipal, TenantPrincipal
from agent_fabric.security.tenant_context import set_tenant_context

bearer_scheme = HTTPBearer(auto_error=False, scheme_name="OIDC Bearer")


async def get_current_principal(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    session: DatabaseSession,
) -> AuthenticatedPrincipal:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Bearer authentication is required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    verifier = getattr(request.app.state, "oidc_verifier", None)
    if verifier is None:
        raise HTTPException(status_code=503, detail="Authentication service is unavailable.")

    try:
        claims = await verifier.verify(credentials.credentials)
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Bearer token is invalid.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    except OIDCConfigurationError as exc:
        raise HTTPException(status_code=503, detail="OIDC identity provider is unavailable.") from exc

    settings = get_settings()
    repository = IdentityRepository(session)
    user = await repository.get_user_by_external_subject(
        identity_provider=settings.oidc_identity_provider,
        subject=claims["sub"],
    )
    if user is None:
        # No automatic account provisioning: identities must be provisioned
        # and linked by an administrator-controlled process.
        raise HTTPException(status_code=403, detail="Identity is not provisioned in Agent Fabric.")

    return AuthenticatedPrincipal(
        user=user,
        subject=claims["sub"],
        issuer=claims["iss"],
    )


async def get_current_tenant_principal(
    principal: Annotated[AuthenticatedPrincipal, Depends(get_current_principal)],
    session: DatabaseSession,
    x_client_id: Annotated[UUID, Header(alias="X-Client-ID")],
) -> TenantPrincipal:
    # The header is an untrusted selector, not authorization. It is used to
    # establish a provisional RLS scope; membership is then checked inside
    # that scope against the authenticated local user.
    await set_tenant_context(session, x_client_id)
    repository = IdentityRepository(session)
    membership = await repository.get_active_membership(
        user_id=principal.user.id,
        client_id=x_client_id,
    )
    if membership is None:
        raise HTTPException(status_code=403, detail="No active membership for the requested client.")

    return TenantPrincipal(
        principal=principal,
        membership=membership,
        client_id=x_client_id,
    )


CurrentPrincipal = Annotated[AuthenticatedPrincipal, Depends(get_current_principal)]
CurrentTenantPrincipal = Annotated[TenantPrincipal, Depends(get_current_tenant_principal)]
