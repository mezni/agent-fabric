from typing import Protocol, runtime_checkable

from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
)


@runtime_checkable
class AccessTokenIssuer(Protocol):
    async def issue(
        self,
        *,
        principal: AuthenticatedPrincipal,
        expires_in_seconds: int,
    ) -> str:
        """Issue an Agent Fabric access token."""
        ...


@runtime_checkable
class AccessTokenVerifier(Protocol):
    async def verify(
        self,
        token: str,
    ) -> AuthenticatedPrincipal:
        """
        Verify an Agent Fabric access token.

        Raise an authentication error if the token is invalid,
        expired, or otherwise unacceptable.
        """
        ...
