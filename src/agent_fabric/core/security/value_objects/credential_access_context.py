from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class CredentialAccessContext:
    """Trusted context for credential access authorization.

    This context identifies who is requesting credential access and under
    what conditions. It is constructed by the runtime from validated
    execution context, not from untrusted request fields.

    The credential resolver uses this context to:
    1. Validate the caller's technical identity
    2. Validate tenant and provider ownership
    3. Validate access to the requested reference

    Attributes:
        execution_id: Identifier for the current execution.
        tenant_id: The tenant making the request (validated membership).
        provider_id: The provider being accessed (validated ownership).
        actor_id: The identity making the request (user or service).
        actor_type: "user" or "service" - type of actor.
        correlation_id: Identifier linking related operations.
    """

    execution_id: UUID
    tenant_id: UUID
    provider_id: UUID
    actor_id: UUID
    actor_type: str  # "user" or "service"
    correlation_id: UUID

    def __post_init__(self) -> None:
        """Validate the credential access context."""
        valid_actor_types = ("user", "service")
        if self.actor_type not in valid_actor_types:
            raise ValueError(
                f"actor_type must be one of {valid_actor_types}, got {self.actor_type}"
            )
        if not self.execution_id:
            raise ValueError("execution_id must not be empty")
        if not self.tenant_id:
            raise ValueError("tenant_id must not be empty")
        if not self.provider_id:
            raise ValueError("provider_id must not be empty")
        if not self.actor_id:
            raise ValueError("actor_id must not be empty")
        if not self.correlation_id:
            raise ValueError("correlation_id must not be empty")
