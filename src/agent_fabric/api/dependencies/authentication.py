from collections.abc import Callable
from functools import lru_cache

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from agent_fabric.adapters.authentication.jwt_token_service import (
    JwtTokenService,
)
from agent_fabric.config import get_settings
from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
)
from agent_fabric.core.authentication.enums.principal_type import PrincipalType
from agent_fabric.core.authentication.exceptions import InvalidAccessTokenError
from agent_fabric.core.authentication.ports.token_service import (
    AccessTokenVerifier,
)

bearer_scheme = HTTPBearer(auto_error=False)


class _LazyAccessTokenVerifier:
    """Defer JWT verifier construction until the first verification.

    This keeps unauthenticated requests from failing with a 500 when JWT keys
    are not configured: missing credentials are rejected before verify() is
    called. Configuration/key errors surface on the first actual verification.
    """

    def __init__(self) -> None:
        self._verifier: AccessTokenVerifier | None = None

    def _get_verifier(self) -> AccessTokenVerifier:
        if self._verifier is None:
            settings = get_settings()
            if not settings.jwt_private_key_path or not settings.jwt_public_key_path:
                raise RuntimeError(
                    "JWT key paths are not configured. "
                    "Set jwt_private_key_path and jwt_public_key_path."
                )
            self._verifier = JwtTokenService(
                private_key_path=settings.jwt_private_key_path,
                public_key_path=settings.jwt_public_key_path,
                issuer=settings.jwt_issuer,
                audience=settings.jwt_audience,
            )
        return self._verifier

    async def verify(self, token: str) -> AuthenticatedPrincipal:
        return await self._get_verifier().verify(token)


@lru_cache
def get_access_token_verifier() -> AccessTokenVerifier:
    """Provide the configured JWT verifier.

    The verifier is process-scoped and constructed lazily on first use. Key
    rotation requires a deliberate cache refresh or an application restart.
    """
    return _LazyAccessTokenVerifier()


async def get_current_principal(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    verifier: AccessTokenVerifier = Depends(get_access_token_verifier),
) -> AuthenticatedPrincipal:
    """Authenticate the request using its bearer access token."""

    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        return await verifier.verify(credentials.credentials)
    except InvalidAccessTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None


def require_principal_type(
    expected_type: PrincipalType,
) -> Callable[..., AuthenticatedPrincipal]:
    """Build a dependency restricting the accepted principal type."""

    async def dependency(
        principal: AuthenticatedPrincipal = Depends(get_current_principal),
    ) -> AuthenticatedPrincipal:
        if principal.principal_type is not expected_type:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="This identity type is not permitted.",
            )

        return principal

    return dependency


async def get_current_user(
    principal: AuthenticatedPrincipal = Depends(get_current_principal),
) -> AuthenticatedPrincipal:
    """Require an authenticated user principal."""
    if principal.principal_type is not PrincipalType.USER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="A user identity is required.",
        )
    return principal


async def get_current_service_identity(
    principal: AuthenticatedPrincipal = Depends(get_current_principal),
) -> AuthenticatedPrincipal:
    """Require an authenticated service identity principal."""
    if principal.principal_type is not PrincipalType.SERVICE_IDENTITY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="A service identity is required.",
        )
    return principal
