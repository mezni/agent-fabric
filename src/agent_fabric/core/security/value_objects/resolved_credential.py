from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
from uuid import UUID

from agent_fabric.core.security.value_objects.credential_reference import (
    CredentialReference,
)


@dataclass(frozen=True)
class ResolvedCredential:
    """Resolved credential returned by the CredentialResolver.

    This object wraps a credential value with metadata about its origin
    and lifecycle. The credential value should be used immediately by the
    caller and not persisted, logged, or exposed in any way.

    Attributes:
        value: The resolved credential secret value.
        reference: The credential reference that was resolved.
        resolved_at: When the credential was resolved.
        expires_at: Optional expiration time, if the credential has a
            known expiry.
        secret_id: Optional internal identifier for the secret in the
            secret management system.
    """

    value: str
    reference: CredentialReference
    resolved_at: str  # ISO 8601 string
    expires_at: Optional[str] = None  # ISO 8601 string, None if no expiry
    secret_id: Optional[UUID] = None

    def __post_init__(self) -> None:
        """Validate the resolved credential."""
        if not self.value:
            raise ValueError("credential value must not be empty")
        if not isinstance(self.reference, CredentialReference):
            raise TypeError("reference must be a CredentialReference")
        if not self.resolved_at:
            raise ValueError("resolved_at must not be empty")
        if self.expires_at is not None and not self.expires_at:
            raise ValueError("expires_at must not be empty if provided")
