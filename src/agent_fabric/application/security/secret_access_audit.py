from __future__ import annotations

from typing import Protocol

from agent_fabric.core.security.value_objects.resolved_credential import (
    ResolvedCredential,
)
from agent_fabric.core.llm.value_objects.model_reference import ModelReference


class SecretAccessAudit(Protocol):
    """Protocol for recording credential access audit events.

    Records metadata-only information about credential access attempts.
    Never records secret values, API keys, tokens, or sensitive payloads.

    Both successful and denied access attempts must be recorded.
    """

    async def record_secret_access(
        self,
        *,
        tenant_id: str,
        provider_id: str,
        secret_reference: str,
        identity_id: str,
        execution_id: str,
        outcome: str,
    ) -> None:
        """Record a credential access event.

        Args:
            tenant_id: The tenant making the request.
            provider_id: The provider being accessed.
            secret_reference: The credential reference that was accessed
                (or attempted to access). Never contains secret values.
            identity_id: The identity (user or service) that made the request.
            execution_id: The execution identifier.
            outcome: "success" or "denied" or "error".
        """
        ...
