import asyncio

from uuid import uuid4
from datetime import UTC, datetime, timedelta

import pytest

from agent_fabric.core.authentication import (
    AuthenticatedPrincipal,
    IdentityClaims,
    PrincipalType,
)
from agent_fabric.core.identity.enums import IdentityProviderType


class FakeIdentityProvider:
    async def verify_identity_token(
        self,
        identity_token: str,
    ) -> IdentityClaims:
        now = datetime.now(UTC)

        return IdentityClaims(
            issuer="https://identity.example.com",
            subject="external-123",
            provider=IdentityProviderType.OIDC,
            issued_at=now,
            expires_at=now + timedelta(hours=1),
        )


class FakeCredentialAuthenticator:
    async def authenticate(self, *, email, password):
        return None


class FakeTokenIssuer:
    async def issue(
        self,
        *,
        principal: AuthenticatedPrincipal,
        expires_in_seconds: int,
    ) -> str:
        return "test-token"


class FakeTokenVerifier:
    async def verify(self, token: str) -> AuthenticatedPrincipal:
        return AuthenticatedPrincipal(
            principal_id=uuid4(),
            principal_type=PrincipalType.USER,
        )


def test_identity_provider_protocol() -> None:
    from agent_fabric.core.authentication import IdentityProvider

    provider = FakeIdentityProvider()

    assert isinstance(provider, IdentityProvider)

    claims = asyncio.run(provider.verify_identity_token("test-token"))

    assert claims.subject == "external-123"


def test_credential_authenticator_protocol() -> None:
    from agent_fabric.core.authentication import CredentialAuthenticator

    assert isinstance(FakeCredentialAuthenticator(), CredentialAuthenticator)


def test_token_issuer_protocol() -> None:
    from agent_fabric.core.authentication import AccessTokenIssuer

    assert isinstance(FakeTokenIssuer(), AccessTokenIssuer)


def test_token_verifier_protocol() -> None:
    from agent_fabric.core.authentication import AccessTokenVerifier

    assert isinstance(FakeTokenVerifier(), AccessTokenVerifier)
