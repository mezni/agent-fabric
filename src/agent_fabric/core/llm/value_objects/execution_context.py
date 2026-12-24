from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class ExecutionContext:
    """Trusted execution context established by the authenticated runtime.

    This context must not be constructed from untrusted request fields.
    The API authentication layer establishes the user identity.
    The runtime establishes the agent and execution identity.
    The tenant comes from validated membership or a validated service identity.

    Attributes:
        execution_id: Unique identifier for this execution.
        correlation_id: Identifier linking related operations.
        tenant_id: Validated tenant membership ID.
        agent_id: Validated agent identifier.
        actor_type: "user" or "service" - who is making the request.
        actor_id: The user or service identity.
    """

    execution_id: UUID
    correlation_id: UUID
    tenant_id: UUID
    agent_id: UUID
    actor_type: str  # "user" or "service"
    actor_id: UUID

    def __post_init__(self) -> None:
        """Validate the execution context fields."""
        valid_actor_types = ("user", "service")
        if self.actor_type not in valid_actor_types:
            raise ValueError(
                f"actor_type must be one of {valid_actor_types}, got {self.actor_type}"
            )
        if not self.execution_id:
            raise ValueError("execution_id must not be empty")
        if not self.correlation_id:
            raise ValueError("correlation_id must not be empty")
        if not self.tenant_id:
            raise ValueError("tenant_id must not be empty")
        if not self.agent_id:
            raise ValueError("agent_id must not be empty")
        if not self.actor_id:
            raise ValueError("actor_id must not be empty")
