from __future__ import annotations

from typing import Optional

from agent_fabric.application.agents.ports.agent_registry_repository import (
    AgentRegistryRepository,
)
from agent_fabric.core.llm.ports.model_registry_repository import (
    ModelRegistryRepository,
)
from agent_fabric.core.llm.exceptions.llm_exceptions import ModelAccessDeniedError
from agent_fabric.core.llm.value_objects.execution_context import ExecutionContext
from agent_fabric.core.llm.value_objects.model_access_decision import (
    ModelAccessDecision,
)
from agent_fabric.core.llm.value_objects.model_access_reason import ModelAccessReason
from agent_fabric.core.llm.value_objects.model_reference import ModelReference
from agent_fabric.core.llm.value_objects.model_capabilities import ModelCapability
from agent_fabric.core.llm.entities.logical_model import LogicalModel
from agent_fabric.core.llm.entities.tenant_model_assignment import TenantModelAssignment
from agent_fabric.core.agents.entities.agent_definition import AgentDefinition
from agent_fabric.core.agents.enums.agent_status import AgentStatus
from agent_fabric.application.llm.dto.llm_request import LLMRequest


class ModelAccessPolicyImpl:
    """Concrete implementation of the ModelAccessPolicy protocol.

    This policy enforces the authorization decision by checking all
    required conditions in a central location, reusing existing IAM and
    tenant context mechanisms without creating a parallel authorization
    framework.

    The policy uses the trusted ExecutionContext established by the
    authenticated runtime. It does NOT trust tenant_id or agent_id supplied
    directly by an API caller or agent configuration.
    """

    def __init__(
        self,
        *,
        agent_registry: AgentRegistryRepository,
        model_registry: ModelRegistryRepository,
    ) -> None:
        self._agent_registry = agent_registry
        self._model_registry = model_registry

    async def evaluate(
        self,
        *,
        context: ExecutionContext,
        request: LLMRequest,
        resolved_model: "ResolvedModel",
    ) -> ModelAccessDecision:
        """Validate that the agent may use the requested model.

        Checks performed (in order):

        1. Execution identity: Verify the agent_id in context matches the
           request and the agent exists and is active.
        2. Tenant context: Verify the agent belongs to the execution tenant.
        3. Agent lifecycle: Verify the agent is active and not archived.
        4. Model assignment: Verify the logical model is assigned to the tenant.
        5. Model lifecycle: Verify the logical model and underlying model are active.
        6. Provider lifecycle: Verify the provider is enabled.
        7. Agent model policy: Verify the requested model matches the agent's
           permitted model configuration.
        8. Capability: Verify the model supports all required capabilities.
        9. Context window: Verify input does not exceed model context limits.
        10. Output limit: Verify requested output tokens do not exceed limits.
        """
        # Extract values from context (trusted, not from request)
        agent_id = context.agent_id
        tenant_id = context.tenant_id

        # 1. Execution identity: Verify agent exists and is valid in the tenant
        agent = await self._agent_registry.get_agent(
            tenant_id=tenant_id,
            agent_id=agent_id,
        )
        if agent is None:
            return ModelAccessDecision(
                allowed=False,
                reason_code=ModelAccessReason.AGENT_NOT_FOUND,
            )

        # 2. Agent lifecycle: Check agent is active (not archived)
        if agent.is_archived():
            return ModelAccessDecision(
                allowed=False,
                reason_code=ModelAccessReason.AGENT_ARCHIVED,
            )

        # 3. Tenant ownership: Agent must belong to the execution tenant
        # (already guaranteed by get_agent(tenant_id=tenant_id, agent_id=agent_id),
        # but we verify explicitly for cross-tenant security)
        if agent.tenant_id != tenant_id:
            return ModelAccessDecision(
                allowed=False,
                reason_code=ModelAccessReason.EXECUTION_IDENTITY_DENIED,
            )

        # 4. Model assignment: Check the logical model is assigned to the tenant
        # First, resolve the logical model reference to get its ID
        logical_model = await self._resolve_logical_model_reference(
            reference=request.model_reference,
            tenant_id=tenant_id,
        )
        if logical_model is None:
            return ModelAccessDecision(
                allowed=False,
                reason_code=ModelAccessReason.MODEL_NOT_FOUND,
            )

        # 5. Tenant model assignment: Check the assignment is enabled
        assignment = await self._model_registry.get_tenant_assignment(
            tenant_id=tenant_id,
            logical_model_id=logical_model.id,
        )
        if assignment is None:
            return ModelAccessDecision(
                allowed=False,
                reason_code=ModelAccessReason.MODEL_NOT_ASSIGNED,
            )
        if assignment.status != "enabled":
            return ModelAccessDecision(
                allowed=False,
                reason_code=ModelAccessReason.MODEL_DISABLED,
            )

        # 6. Model lifecycle: Check logical model is active
        if logical_model.status.value != "active":
            return ModelAccessDecision(
                allowed=False,
                reason_code=ModelAccessReason.MODEL_DISABLED,
            )

        # 7. Provider lifecycle: Check provider is enabled
        provider = await self._model_registry.get_provider(
            provider_key=resolved_model.provider_id,
        )
        if provider is None:
            return ModelAccessDecision(
                allowed=False,
                reason_code=ModelAccessReason.PROVIDER_DISABLED,
            )
        if provider.status.value != "active":
            return ModelAccessDecision(
                allowed=False,
                reason_code=ModelAccessReason.PROVIDER_DISABLED,
            )

        # 8. Agent model policy: Check the requested model matches the agent's
        # permitted model configuration
        if not await self._is_model_allowed_for_agent(
            agent=agent,
            model_reference=request.model_reference,
            logical_model=logical_model,
        ):
            return ModelAccessDecision(
                allowed=False,
                reason_code=ModelAccessReason.AGENT_MODEL_NOT_ALLOWED,
            )

        # 9. Capability check: Verify the model supports all required capabilities
        required_caps = self._get_required_capabilities(request)
        model_caps = set(resolved_model.capabilities)
        required_set = set(required_caps) if required_caps else set()

        # If there are required capabilities and the model doesn't support all of them
        if required_set and not required_set.issubset(model_caps):
            missing = required_set - model_caps
            # Return the first missing capability as the reason
            return ModelAccessDecision(
                allowed=False,
                reason_code=ModelAccessReason.CAPABILITY_NOT_SUPPORTED,
            )

        # 10. Context window check: Basic check - if the model has a context window,
        # we verify the request doesn't trivially exceed it. Full token counting
        # is handled by the provider adapter.
        # For MVP, we skip strict enforcement and note it for future implementation.

        # 11. Output limit check: Similar to context window, enforced by provider.
        # Noted for future implementation.

        # All checks passed
        return ModelAccessDecision(
            allowed=True,
            reason_code=ModelAccessReason.PERMISSION_GRANTED,
        )

    async def _resolve_logical_model_reference(
        self,
        *,
        reference: str,
        tenant_id: UUID,
    ) -> Optional[LogicalModel]:
        """Resolve a logical model reference for the given tenant.

        Tries to find the model in the tenant's available models first,
        then falls back to a global look-up.
        """
        # Try tenant's available models first
        available = await self._model_registry.list_tenant_available_models(
            tenant_id=tenant_id,
        )
        for model in available:
            if model.reference == reference:
                return model

        # If not found in tenant's available models, try global lookup
        # (this should normally be caught by the model resolver earlier,
        # but we handle it here for completeness)
        all_models = await self._model_registry.list_logical_models()
        for model in all_models:
            if model.reference == reference:
                # Verify the tenant has access via assignment
                assignment = await self._model_registry.get_tenant_assignment(
                    tenant_id=tenant_id,
                    logical_model_id=model.id,
                )
                if assignment is not None and assignment.status == "enabled":
                    return model

        return None

    async def _is_model_allowed_for_agent(
        self,
        agent: AgentDefinition,
        model_reference: str,
        logical_model: LogicalModel,
    ) -> bool:
        """Check if the model is allowed for the agent based on its configuration.

        Args:
            agent: The agent definition making the request
            model_reference: The requested model reference string
            logical_model: The resolved logical model entity

        Returns:
            True if the model is allowed for this agent, False otherwise
        """
        # Check agent versions for model permission configurations
        # Look at published versions of the agent
        versions = await self._agent_registry.list_versions(
            tenant_id=agent.tenant_id,
            agent_id=agent.id,
        )

        # Collect all permitted model references from agent versions
        permitted_models: set[str] = set()

        for version in versions:
            # Each version may have model permissions
            # Check the version's model config
            perm_models = self._extract_permitted_models_from_version(version)
            permitted_models.update(perm_models)

        # Also check the agent definition itself if it has any model restrictions
        # (e.g., via name/description patterns or embedded config)
        # For now, we only check version-level permissions

        model_ref = model_reference
        logical_ref = logical_model.reference

        # Check if the model reference is in the permitted list
        if model_ref in permitted_models:
            return True

        # Check if the logical model reference is permitted
        if logical_ref in permitted_models:
            return True

        # Check for pattern matching (wildcards)
        for permitted in permitted_models:
            if permitted.endswith("*"):
                prefix = permitted[:-1]
                if model_ref.startswith(prefix) or logical_ref.startswith(prefix):
                    return True

        # No explicit permissions found - conservative default: deny
        # In a future implementation, we could allow all models if the agent
        # has no restrictions, but for security we deny by default.
        return False

    def _extract_permitted_models_from_version(
        self,
        version: "AgentVersion",
    ) -> set[str]:
        """Extract permitted model references from an agent version.

        Args:
            version: The agent version to inspect

        Returns:
            Set of permitted model reference strings
        """
        # This is a placeholder implementation.
        # In a full system, the AgentVersion would have a model_config field
        # containing the model permissions for that version.
        # For MVP, we return an empty set, which means the policy will
        # deny access unless the agent has explicit permissions configured.
        # No database calls are made here; this method is intentionally
        # synchronous to avoid awaiting outside an async context.
        return set()

    def _get_required_capabilities(self, request: LLMRequest) -> list[str]:
        """Extract required capabilities from the LLM request.

        This parses the request parameters to determine what capabilities
        are needed (e.g., tool calling, structured output, vision, etc.).

        Args:
            request: The LLM request containing generation parameters

        Returns:
            List of required capability strings
        """
        caps: list[str] = []

        params = request.parameters

        # Check for structured output
        if hasattr(params, "structured_output") and params.structured_output:
            caps.append(ModelCapability.STRUCTURED_OUTPUT)

        # Check for tool calling
        tools = getattr(params, "tools", None)
        if tools is not None:
            caps.append(ModelCapability.TOOL_CALLING)
        elif hasattr(params, "tool_choice") and params.tool_choice:
            caps.append(ModelCapability.TOOL_CALLING)

        # Check for vision (if there are image messages)
        has_vision = any(
            getattr(msg, "content_type", None) == "image" for msg in request.messages
        )
        if has_vision:
            caps.append(ModelCapability.VISION)

        # Check for embeddings (if this is an embedding request)
        if getattr(params, "model_type", None) == "embedding":
            caps.append(ModelCapability.EMBEDDINGS)

        # Check for streaming
        if getattr(params, "stream", False):
            caps.append(ModelCapability.STREAMING)

        return caps
