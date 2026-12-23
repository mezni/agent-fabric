from uuid import uuid4

import pytest

from agent_fabric.core.identity import Credential, PasswordHash


def create_credential() -> Credential:
    return Credential(
        user_id=uuid4(),
        password_hash=PasswordHash("$argon2id$v=19$m=65536,t=3,p=4$c2FsdA$aGFzaA"),
    )


def test_credential_creation() -> None:
    credential = create_credential()

    assert credential.user_id is not None
    assert isinstance(credential.password_hash, PasswordHash)
    assert credential.created_at.tzinfo is not None
    assert credential.updated_at.tzinfo is not None


def test_credential_can_change_password_hash() -> None:
    credential = create_credential()
    previous_hash = credential.password_hash

    new_hash = PasswordHash("$argon2id$v=19$m=65536,t=3,p=4$bmV3c2FsdA$bmV3aGFzaA")

    credential.change_password(new_hash)

    assert credential.password_hash == new_hash
    assert credential.password_hash != previous_hash
    assert credential.updated_at >= credential.created_at


def test_credential_rejects_plaintext_password() -> None:
    with pytest.raises(TypeError):
        Credential(
            user_id=uuid4(),
            password_hash="my-password",  # type: ignore[arg-type]
        )


def test_credential_rejects_invalid_user_id() -> None:
    with pytest.raises(TypeError):
        Credential(
            user_id="not-a-uuid",  # type: ignore[arg-type]
            password_hash=PasswordHash("$argon2id$v=19$m=65536,t=3,p=4$c2FsdA$aGFzaA"),
        )


def test_credential_rejects_naive_timestamps() -> None:
    from datetime import datetime

    with pytest.raises(ValueError):
        Credential(
            user_id=uuid4(),
            password_hash=PasswordHash("$argon2id$v=19$m=65536,t=3,p=4$c2FsdA$aGFzaA"),
            created_at=datetime(2026, 1, 1),
        )
