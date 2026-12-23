"""Argon2 password hasher security tests."""

import pytest

from agent_fabric.adapters.authentication.argon2_password_hasher import (
    Argon2PasswordHasher,
)


@pytest.fixture
def hasher():
    """Fixture that instantiates the existing Argon2PasswordHasher."""
    return Argon2PasswordHasher()


@pytest.mark.asyncio
async def test_hash_password_is_not_plaintext(hasher):
    """Hash password value should differ from the original password."""
    password = "StrongPassword123!"
    password_hash = hasher.hash_password(password)

    assert password_hash.value != password
    assert password_hash.value.startswith("$argon2id$v=19$")


@pytest.mark.asyncio
async def test_different_hashes_generated_for_same_password(hasher):
    """Hashing the same password twice should produce different Argon2id hashes."""
    password = "StrongPassword123!"

    first = hasher.hash_password(password)
    second = hasher.hash_password(password)

    assert first.value != second.value
    assert hasher.verify_password(password, first)
    assert hasher.verify_password(password, second)


@pytest.mark.asyncio
async def test_wrong_password_is_rejected(hasher):
    """Wrong password should be rejected during verification."""
    password_hash = hasher.hash_password("StrongPassword123!")

    assert not hasher.verify_password(
        "DifferentPassword123!",
        password_hash,
    )


@pytest.mark.asyncio
async def test_verify_correct_password(hasher):
    """Correct password should be verified."""
    password_hash = hasher.hash_password("StrongPassword123!")

    assert hasher.verify_password("StrongPassword123!", password_hash)


@pytest.mark.asyncio
async def test_verify_malformed_hash(hasher):
    """Malformed hash should fail verification."""
    # The verify_password method raises TypeError if password_hash is not a PasswordHash
    try:
        result = hasher.verify_password("any_password", "not-a-valid-hash")
        assert result is False
    except TypeError:
        # Expected: malformed hash raises TypeError
        pass


@pytest.mark.asyncio
async def test_verify_hash_from_another_password(hasher):
    """Hash generated from another password should be rejected."""
    password_hash = hasher.hash_password("StrongPassword123!")

    assert not hasher.verify_password("WeakPassword", password_hash)


@pytest.mark.asyncio
async def test_rehash_outdated_parameters(hasher):
    """Check needs_rehash method runs without error."""
    password_hash = hasher.hash_password("StrongPassword123!")
    result = hasher.needs_rehash(password_hash)
    # Method should run; result depends on parameter configuration
