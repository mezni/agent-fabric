from uuid import uuid4

import pytest

from agent_fabric.core.identity import (
    ExternalIdentity,
    IdentityProviderType,
)


def test_external_identity_creation() -> None:
    user_id = uuid4()

    identity = ExternalIdentity(
        user_id=user_id,
        issuer="https://identity.example.com",
        subject="external-subject-123",
        provider=IdentityProviderType.OIDC,
    )

    assert identity.user_id == user_id
    assert identity.issuer == "https://identity.example.com"
    assert identity.subject == "external-subject-123"
    assert identity.provider == IdentityProviderType.OIDC


def test_external_identity_preserves_subject_case() -> None:
    identity = ExternalIdentity(
        user_id=uuid4(),
        issuer="https://identity.example.com",
        subject="AbC-123",
        provider=IdentityProviderType.OIDC,
    )

    assert identity.subject == "AbC-123"


@pytest.mark.parametrize(
    ("issuer", "subject"),
    [
        ("", "subject-123"),
        ("   ", "subject-123"),
        ("https://identity.example.com", ""),
        ("https://identity.example.com", "   "),
    ],
)
def test_external_identity_rejects_empty_identifiers(
    issuer: str,
    subject: str,
) -> None:
    with pytest.raises(ValueError):
        ExternalIdentity(
            user_id=uuid4(),
            issuer=issuer,
            subject=subject,
            provider=IdentityProviderType.OIDC,
        )


def test_external_identity_is_immutable() -> None:
    identity = ExternalIdentity(
        user_id=uuid4(),
        issuer="https://identity.example.com",
        subject="subject-123",
        provider=IdentityProviderType.OIDC,
    )

    with pytest.raises(AttributeError):
        identity.subject = "different-subject"  # type: ignore[misc]
