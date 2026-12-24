from __future__ import annotations

from typing import Protocol

from agent_fabric.core.llm.value_objects.model_access_decision import (
    ModelAccessDecision,
)
from agent_fabric.core.llm.value_objects.model_reference import ModelReference
from agent_fabric.core.llm.value_objects.execution_context import ExecutionContext


class ModelAccessPolicy(Protocol):
    """Application-level authorization contract for LLM model access.

    The gateway calls `evaluate` before invoking a provider. The
    implementation must validate all of the following without creating a
    parallel authorization framework — it reuses existing IAM and tenant
    context mechanisms.

    For background executions, the policy uses the authenticated execution
    identity and explicitly validated tenant context. A user ID is not always
    available, so the policy must handle `context.actor_type` values gracefully.

    The policy must NOT trust tenant_id or agent_id supplied directly by
    an API caller or agent configuration. It must use the trusted execution
    context established by the runtime.
    """

    async def evaluate(
        self,
        *,
        context: ExecutionContext,
        request: "LLMRequest",
        resolved_model: "ResolvedModel",
    ) -> ModelAccessDecision:
        """Validate that the agent may use the requested model.

        All of the following must be checked:

        1. The agent belongs to the execution tenant.
        2. The tenant is permitted to use the logical model.
        3. The agent is allowed to use the model.
        4. Required capabilities are supported by the resolved model.
        5. Tenant quotas and model restrictions are respected.

        If any check fails, the method must return a ModelAccessDecision
        with allowed=False and an appropriate reason_code. It must not
        silently allow the request.

        Args:
            context: The trusted execution context established by the
                authenticated runtime. Do not construct this from request
                fields.
            request: The canonical LLM request. Note: request.tenant_id
                and request.agent_id are available but must be verified
                against the trusted context, not used as authority.
            resolved_model: The model resolved by the model resolver port.

        Returns:
            ModelAccessDecision with allowed=True if all checks pass,
            or allowed=False with a reason_code explaining the denial.
        """
        ...
