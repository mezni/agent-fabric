from typing import Protocol, runtime_checkable

from agent_fabric.core.identity.value_objects.password_hash import PasswordHash


@runtime_checkable
class PasswordHasher(Protocol):
    def hash_password(self, password: str) -> PasswordHash:
        """Hash a plaintext password."""
        ...

    def verify_password(
        self,
        password: str,
        password_hash: PasswordHash,
    ) -> bool:
        """Verify a plaintext password against its stored hash."""
        ...

    def needs_rehash(self, password_hash: PasswordHash) -> bool:
        """Check whether a stored hash needs updating."""
        ...
