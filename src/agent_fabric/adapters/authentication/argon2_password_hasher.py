from argon2 import PasswordHasher as Argon2LibraryHasher
from argon2.exceptions import VerificationError

from agent_fabric.core.identity.ports.password_hasher import PasswordHasher
from agent_fabric.core.identity.value_objects.password_hash import PasswordHash


class Argon2PasswordHasher:
    """
    Argon2id password hashing implementation.

    Passwords are not trimmed or normalized. The exact password supplied
    by the user is used for both hashing and verification.
    """

    MIN_PASSWORD_LENGTH = 12
    MAX_PASSWORD_BYTES = 1024

    def __init__(self) -> None:
        self._hasher = Argon2LibraryHasher(
            time_cost=3,
            memory_cost=65536,
            parallelism=4,
            hash_len=32,
            salt_len=16,
        )

    @classmethod
    def _validate_password(cls, password: str) -> None:
        if not isinstance(password, str):
            raise TypeError("Password must be a string.")

        if len(password) < cls.MIN_PASSWORD_LENGTH:
            raise ValueError(
                f"Password must contain at least {cls.MIN_PASSWORD_LENGTH} characters."
            )

        if len(password.encode("utf-8")) > cls.MAX_PASSWORD_BYTES:
            raise ValueError(
                f"Password cannot exceed {cls.MAX_PASSWORD_BYTES} UTF-8 bytes."
            )

    def hash_password(self, password: str) -> PasswordHash:
        self._validate_password(password)

        encoded_hash = self._hasher.hash(password)

        return PasswordHash(encoded_hash)

    def verify_password(
        self,
        password: str,
        password_hash: PasswordHash,
    ) -> bool:
        if not isinstance(password_hash, PasswordHash):
            raise TypeError("password_hash must be a PasswordHash.")

        if not isinstance(password, str):
            return False

        try:
            return self._hasher.verify(password_hash.value, password)
        except VerificationError:
            return False

    def needs_rehash(self, password_hash: PasswordHash) -> bool:
        if not isinstance(password_hash, PasswordHash):
            raise TypeError("password_hash must be a PasswordHash.")

        try:
            return self._hasher.check_needs_rehash(password_hash.value)
        except VerificationError:
            return True
