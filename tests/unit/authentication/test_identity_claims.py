from datetime import UTC, datetime, timedelta

import pytest

from agent_fabric.core.authentication import IdentityClaims
from agent_fabric.core.identity.enums import IdentityProviderType
from agent_fabric.core.identity.value_objects import Email


def create_claims() -> IdentityClaims:
    now = datetime.now(UTC)

    return IdentityClaims(
        issuer="https://login.example.com",
        subject="external-subject-123",
        provider=IdentityProviderType.OIDC,
        issued_at=now,
        expires_at=now + timedelta(hours=1),
        email=Email("user@example.com"),
        display_name="Test User",
        email_verified=True,
    )


def test_identity_claims_creation() -> None:
    claims = create_claims()

    assert claims.issuer == "https://login.example.com"
    assert claims.subject == "external-subject-123"
    assert claims.provider == IdentityProviderType.OIDC
    assert claims.email_verified is True


def test_identity_claims_normalize_display_name() -> None:
    now = datetime.now(UTC)

    claims = IdentityClaims(
        issuer="https://login.example.com",
        subject="subject-123",
        provider=IdentityProviderType.OIDC,
        issued_at=now,
        expires_at=now + timedelta(hours=1),
        display_name=" Test User ",
    )

    assert claims.display_name == "Test User"


def test_identity_claims_reject_empty_issuer() -> None:
    now = datetime.now(UTC)

    with pytest.raises(ValueError):
        IdentityClaims(
            issuer=" ",
            subject="subject-123",
            provider=IdentityProviderType.OIDC,
            issued_at=now,
            expires_at=now + timedelta(hours=1),
        )


def test_identity_claims_reject_empty_subject() -> None:
    now = datetime.now(UTC)

    with pytest.raises(ValueError):
        IdentityClaims(
            issuer="https://login.example.com",
            subject="",
            provider=IdentityProviderType.OIDC,
            issued_at=now,
            expires_at=now + timedelta(hours=1),
        )


def test_identity_claims_require_aware_timestamps() -> None:
    with pytest.raises(ValueError):
        IdentityClaims(
            issuer="https://login.example.com",
            subject="subject-123",
            provider=IdentityProviderType.OIDC,
            issued_at=datetime(2026, 1, 1),
            expires_at=datetime(2026, 1, 2),
        )


def test_identity_claims_reject_invalid_time_range() -> None:
    now = datetime.now(UTC)

    with pytest.raises(ValueError):
        IdentityClaims(
            issuer="https://login.example.com",
            subject="subject-123",
            provider=IdentityProviderType.OIDC,
            issued_at=now,
            expires_at=now,
        )


def test_identity_claims_are_immutable() -> None:
    claims = create_claims()

    with pytest.raises(AttributeError):
        claims.subject = "another-subject"  # type: ignore[misc]


def test_identity_claims_reject_blank_display_name() -> None:
    now = datetime.now(UTC)

    with pytest.raises(ValueError):
        IdentityClaims(
            issuer="https://login.example.com",
            subject="subject-123",
            provider=IdentityProviderType.OIDC,
            issued_at=now,
            expires_at=now + timedelta(hours=1),
            display_name=" ",
        )
