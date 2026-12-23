import inspect
import secrets
from collections.abc import Callable
from functools import lru_cache

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from agent_fabric.adapters.authentication.argon2_password_hasher import (
    Argon2PasswordHasher,
)
from agent_fabric.adapters.authentication.jwt_token_service import (
    JwtTokenService,
)
from agent_fabric.api.dependencies.database import get_db_session
from agent_fabric.config import get_settings
from agent_fabric.core.authentication.application.local_authentication_service import (
    LocalAuthenticationService,
)
from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
)
from agent_fabric.core.authentication.enums.principal_type import PrincipalType
from agent_fabric.core.authentication.exceptions import InvalidAccessTokenError
from agent_fabric.core.authentication.ports.token_service import (
    AccessTokenIssuer,
    AccessTokenVerifier,
)
from agent_fabric.core.identity.value_objects.password_hash import PasswordHash

bearer_scheme = HTTPBearer(auto_error=False)


class _FallbackVerifier:
    """A verifier that always raises InvalidAccessTokenError.

    Used when JWT key paths are not configured. This keeps unauthenticated
    requests from failing with a 500: the missing-credential check runs first
    and returns 401, while requests that somehow include a bearer token get a
    clean 401 instead of a 500.
    """

    def verify(self, token: str) -> AuthenticatedPrincipal:
        raise InvalidAccessTokenError("Access token verifier not configured.")


@lru_cache
def get_access_token_verifier() -> AccessTokenVerifier:
    """Provide the configured JWT verifier.

    The verifier is process-scoped. Key rotation requires a deliberate cache
    refresh or an application restart.

    If JWT key paths are not configured, a fallback verifier is returned that
    always raises InvalidAccessTokenError. This keeps dependency resolution
    from raising a 500 at startup when keys are missing; unauthenticated
    requests still correctly receive 401.
    """
    settings = get_settings()
    if not settings.jwt_private_key_path or not settings.jwt_public_key_path:
        return _FallbackVerifier()

    return JwtTokenService(
        private_key_path=settings.jwt_private_key_path,
        public_key_path=settings.jwt_public_key_path,
        issuer=settings.jwt_issuer,
        audience=settings.jwt_audience,
    )


def get_access_token_issuer() -> AccessTokenIssuer:
    return get_access_token_verifier()


@lru_cache
def get_password_hasher() -> Argon2PasswordHasher:
    return Argon2PasswordHasher()


@lru_cache
def get_dummy_password_hash() -> PasswordHash:
    return get_password_hasher().hash_password(secrets.token_urlsafe(32))


def get_local_authentication_service(
    session: AsyncSession = Depends(get_db_session),
    password_hasher: Argon2PasswordHasher = Depends(get_password_hasher),
    token_issuer: AccessTokenIssuer = Depends(get_access_token_issuer),
    dummy_password_hash: PasswordHash = Depends(get_dummy_password_hash),
) -> LocalAuthenticationService:
    return LocalAuthenticationService(
        session=session,
        password_hasher=password_hasher,
        token_issuer=token_issuer,
        dummy_password_hash=dummy_password_hash,
    )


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
        result = verifier.verify(credentials.credentials)
        if inspect.isawaitable(result):
            return await result
        return result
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
