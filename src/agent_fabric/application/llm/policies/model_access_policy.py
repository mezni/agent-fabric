from __future__ import annotations

from typing import Protocol

from agent_fabric.core.llm.value_objects.model_reference import ModelReference


class ModelAccessPolicy(Protocol):
    """Application-level authorization contract for LLM model access.

    The gateway calls `authorize` before invoking a provider. The
    implementation must validate all of the following without creating a
    parallel authorization framework — it reuses existing IAM and tenant
    context mechanisms.

    For background executions, the policy uses the authenticated execution
    identity and explicitly validated tenant context. A user ID is not always
    available, so the policy must handle `user_id=None` gracefully.
    """

    async def authorize(
        self,
        *,
        tenant_id: str,
        user_id: str | None,
        agent_id: str,
        resolved_model: "ResolvedModel",
    ) -> None:
        """Validate that the agent may use the requested model.

        All of the following must be checked:

        1. The agent belongs to the supplied tenant.
        2. The tenant is permitted to use the logical model.
        3. The agent is allowed to use the model.
        4. Required capabilities are supported by the resolved model.
        5. Tenant quotas and model restrictions are respected.

        If any check fails, the method must raise an appropriate exception
        (e.g. ModelNotAuthorizedError, ModelCapabilityError). It must not
        silently allow the request.

        Args:
            tenant_id: The tenant making the request.
            user_id: The authenticated user ID, if available (may be None
                for service-agent or background executions).
            agent_id: The agent identifier making the request.
            resolved_model: The model resolved by the model resolver port.

        Raises:
            ModelNotAuthorizedError: If the agent/tenant is not permitted
                to use the model.
            ModelCapabilityError: If the model does not support a required
                capability.
            ModelNotFoundError: If the logical model reference is not
                recognized or accessible.
        """
        ...
