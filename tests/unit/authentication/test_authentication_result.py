from uuid import uuid4
from datetime import UTC, datetime, timedelta

import pytest

from agent_fabric.core.authentication import (
    AuthenticatedPrincipal,
    AuthenticationMethod,
    AuthenticationResult,
    IdentityClaims,
)
from agent_fabric.core.identity.enums import IdentityProviderType


def test_local_authentication_result() -> None:
    principal = AuthenticatedPrincipal.user(uuid4())

    result = AuthenticationResult.create(
        principal=principal,
        method=AuthenticationMethod.LOCAL,
    )

    assert result.principal == principal
    assert result.method == AuthenticationMethod.LOCAL
    assert result.authenticated_at.tzinfo == UTC
    assert result.external_claims is None


def test_external_authentication_result() -> None:
    now = datetime.now(UTC)

    claims = IdentityClaims(
        issuer="https://login.example.com",
        subject="subject-123",
        provider=IdentityProviderType.OIDC,
        issued_at=now,
        expires_at=now + timedelta(hours=1),
    )

    result = AuthenticationResult.create(
        principal=AuthenticatedPrincipal.user(uuid4()),
        method=AuthenticationMethod.OIDC,
        external_claims=claims,
    )

    assert result.external_claims == claims
    assert result.method == AuthenticationMethod.OIDC


def test_local_authentication_rejects_external_claims() -> None:
    now = datetime.now(UTC)

    claims = IdentityClaims(
        issuer="https://login.example.com",
        subject="subject-123",
        provider=IdentityProviderType.OIDC,
        issued_at=now,
        expires_at=now + timedelta(hours=1),
    )

    with pytest.raises(ValueError):
        AuthenticationResult(
            principal=AuthenticatedPrincipal.user(uuid4()),
            method=AuthenticationMethod.LOCAL,
            authenticated_at=now,
            external_claims=claims,
        )


def test_authentication_method_must_match_provider() -> None:
    now = datetime.now(UTC)

    claims = IdentityClaims(
        issuer="https://login.example.com",
        subject="subject-123",
        provider=IdentityProviderType.OIDC,
        issued_at=now,
        expires_at=now + timedelta(hours=1),
    )

    with pytest.raises(ValueError):
        AuthenticationResult(
            principal=AuthenticatedPrincipal.user(uuid4()),
            method=AuthenticationMethod.SAML,
            authenticated_at=now,
            external_claims=claims,
        )


def test_authentication_result_requires_aware_timestamp() -> None:
    with pytest.raises(ValueError):
        AuthenticationResult(
            principal=AuthenticatedPrincipal.user(uuid4()),
            method=AuthenticationMethod.LOCAL,
            authenticated_at=datetime(2026, 1, 1),
        )
