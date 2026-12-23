import pytest

from agent_fabric.adapters.authentication import Argon2PasswordHasher
from agent_fabric.core.identity import PasswordHash, PasswordHasher


@pytest.fixture
def hasher() -> Argon2PasswordHasher:
    return Argon2PasswordHasher()


def test_implements_password_hasher_protocol(
    hasher: Argon2PasswordHasher,
) -> None:
    assert isinstance(hasher, PasswordHasher)


def test_hash_password_returns_argon2id_hash(
    hasher: Argon2PasswordHasher,
) -> None:
    password_hash = hasher.hash_password("Correct-Horse-2026!")

    assert isinstance(password_hash, PasswordHash)
    assert password_hash.value.startswith("$argon2id$v=19$")


def test_password_hash_is_not_plaintext(
    hasher: Argon2PasswordHasher,
) -> None:
    password = "Correct-Horse-2026!"

    password_hash = hasher.hash_password(password)

    assert password_hash.value != password
    assert password not in password_hash.value


def test_same_password_produces_different_hashes(
    hasher: Argon2PasswordHasher,
) -> None:
    password = "Correct-Horse-2026!"

    first_hash = hasher.hash_password(password)
    second_hash = hasher.hash_password(password)

    assert first_hash != second_hash


def test_correct_password_verifies(
    hasher: Argon2PasswordHasher,
) -> None:
    password = "Correct-Horse-2026!"
    password_hash = hasher.hash_password(password)

    assert hasher.verify_password(password, password_hash) is True


def test_incorrect_password_does_not_verify(
    hasher: Argon2PasswordHasher,
) -> None:
    password_hash = hasher.hash_password("Correct-Horse-2026!")

    assert (
        hasher.verify_password(
            "Incorrect-Horse-2026!",
            password_hash,
        )
        is False
    )


def test_short_password_is_rejected(
    hasher: Argon2PasswordHasher,
) -> None:
    with pytest.raises(ValueError):
        hasher.hash_password("short")


def test_empty_password_is_rejected(
    hasher: Argon2PasswordHasher,
) -> None:
    with pytest.raises(ValueError):
        hasher.hash_password("")


def test_oversized_password_is_rejected(
    hasher: Argon2PasswordHasher,
) -> None:
    with pytest.raises(ValueError):
        hasher.hash_password("a" * 1025)


def test_non_string_password_is_rejected(
    hasher: Argon2PasswordHasher,
) -> None:
    with pytest.raises(TypeError):
        hasher.hash_password(12345)  # type: ignore[arg-type]


def test_password_with_surrounding_spaces_is_preserved(
    hasher: Argon2PasswordHasher,
) -> None:
    password = "  Correct-Horse-2026!  "

    password_hash = hasher.hash_password(password)

    assert hasher.verify_password(password, password_hash)
    assert not hasher.verify_password(password.strip(), password_hash)


def test_invalid_hash_returns_false(
    hasher: Argon2PasswordHasher,
) -> None:
    invalid_hash = PasswordHash("$argon2id$v=19$m=65536,t=3,p=4$invalid$invalid")

    assert (
        hasher.verify_password(
            "Correct-Horse-2026!",
            invalid_hash,
        )
        is False
    )


def test_needs_rehash_returns_false_for_current_parameters(
    hasher: Argon2PasswordHasher,
) -> None:
    password_hash = hasher.hash_password("Correct-Horse-2026!")

    assert hasher.needs_rehash(password_hash) is False
