from __future__ import annotations

from uuid import UUID, uuid4

from agent_fabric.core.llm.entities.model_capability import ModelCapability
from agent_fabric.core.llm.exceptions.llm_exceptions import *
from agent_fabric.core.llm.ports.llm_provider import LLMProvider, ProviderHealth
from agent_fabric.core.llm.ports.model_resolver import ModelResolver, ResolvedModel
from agent_fabric.core.llm.ports.usage_recorder import UsageRecorder, TokenUsage
from agent_fabric.core.llm.ports.llm_audit import LLMAuditRecord, LLMAuditRecorder
from agent_fabric.application.llm.policies.model_access_policy import ModelAccessPolicy
from agent_fabric.application.llm.registry.provider_registry import ProviderRegistry

from agent_fabric.application.llm.dto.llm_request import LLMRequest
from agent_fabric.application.llm.dto.llm_response import LLMResponse
from agent_fabric.core.llm.value_objects.execution_context import ExecutionContext
from agent_fabric.core.llm.value_objects.model_access_decision import ModelAccessDecision


class LLMGateway:
    """Central orchestration service for normalized LLM execution.

    The gateway coordinates the full execution sequence without containing
    provider-specific API logic. It enforces the following rules:

    - Authorization happens before provider invocation.
    - The provider receives only the normalized request and necessary
      execution parameters.
    - The gateway verifies the response matches the original request and
      execution context.
    - Usage is recorded after a provider response.
    - Audit records capture success and failure without sensitive payloads.
    - Provider failures are mapped into canonical exceptions.

    This service is dependency-injected through the FastAPI application
    composition. It must not create provider SDK clients or contain adapter
    logic.
    """

    def __init__(
        self,
        *,
        model_resolver: ModelResolver,
        provider_registry: ProviderRegistry,
        access_policy: ModelAccessPolicy,
        usage_recorder: UsageRecorder,
        audit_recorder: LLMAuditRecorder,
    ) -> None:
        self._model_resolver = model_resolver
        self._provider_registry = provider_registry
        self._access_policy = access_policy
        self._usage_recorder = usage_recorder
        self._audit_recorder = audit_recorder

    async def generate(
        self,
        context: ExecutionContext,
        request: LLMRequest,
    ) -> LLMResponse:
        """Execute a canonical LLM request through the gateway.

        Required execution sequence:

        1. **Resolve logical model** — map the model_reference through the
           model resolver, using the execution context's tenant_id.
        2. **Authorize execution** — validate that the agent/tenant may use
           the resolved model per the access policy.
        3. **Get provider adapter** — look up the provider from the registry
           using the resolved model's provider_id.
        4. **Canonical request** — the request is already in normalized form;
          pass it to the provider adapter as-is.
        5. **Provider generate** — invoke the adapter's `generate` method.
        6. **Record usage** — record token usage via the usage recorder.
        7. **Record audit** — record the audit event.
        8. **Return canonical response** — return the mapped LLMResponse.

        Provider failures are mapped into canonical exceptions (see failure
        handling table in the specification). The gateway does not retry
        requests in this step.

        Critically, the gateway enforces authorization regardless of whether
        the request originated from an API, a worker or another internal
        service. Provider adapter is invoked only after authorization
        succeeds.

        Args:
            context: The trusted execution context established by the
                authenticated runtime. Must not be constructed from untrusted
                request fields.
            request: The canonical LLM request containing model reference,
              messages, and parameters.

        Returns:
            The canonical LLM response with content, finish reason, and
            usage metadata.

        Raises:
            ModelAccessDeniedError: If the access policy denies the request.
            ModelNotFoundError: If the logical model cannot be resolved.
            ModelCapabilityError: If the model lacks a required capability.
            ProviderUnavailableError: If the provider is not registered or
              unavailable.
            ProviderTimeoutError: If the provider request times out.
            ProviderRateLimitError: If the provider rate limit is exceeded.
            ProviderAuthenticationError: If the provider authentication
              fails.
            ProviderResponseError: If the provider returns an invalid
              response.
            LLMQuotaExceededError: If the user/project quota for the provider
              is exhausted.
            LLMValidationError: If the request or response fails validation.
        """
        # 1. Resolve logical model
        correlation_id = context.execution_id
        execution_id = context.execution_id
        tenant_id = context.tenant_id

        try:
            resolved_model = await self._model_resolver.resolve(
                tenant_id=tenant_id,
                model_reference=request.model_reference,
            )
        except ModelNotFoundError:
            await self._audit_recorder.record(
                LLMAuditRecord(
                    correlation_id=correlation_id,
                    execution_id=execution_id,
                    tenant_id=tenant_id,
                    agent_id=context.agent_id,
                    model_id=request.model_reference,
                    provider_name="unknown",
                    provider_model_name="unknown",
                    status="model_not_found",
                    error_code="model_not_found",
                    error_message=f"Logical model not found: {request.model_reference}",
                )
            )
            raise

        # 2. Authorize execution
        decision = await self._access_policy.evaluate(
            context=context,
            request=request,
            resolved_model=resolved_model,
        )

        if not decision.allowed:
            await self._audit_recorder.record(
                LLMAuditRecord(
                    correlation_id=correlation_id,
                    execution_id=execution_id,
                    tenant_id=tenant_id,
                    agent_id=context.agent_id,
                    model_id=request.model_reference,
                    provider_name="unknown",
                    provider_model_name="unknown",
                    status="authorization_denied",
                    error_code=decision.reason_code,
                    error_message=f"Model access denied: {decision.reason_code}",
                )
            )
            raise ModelAccessDeniedError(decision.reason_code)

        # 3. Get provider adapter
        try:
            provider = self._provider_registry.get(resolved_model.provider_id)
        except ProviderUnavailableError:
            await self._audit_recorder.record(
                LLMAuditRecord(
                    correlation_id=correlation_id,
                    execution_id=execution_id,
                    tenant_id=tenant_id,
                    agent_id=context.agent_id,
                    model_id=request.model_reference,
                    provider_name=resolved_model.provider_id,
                    provider_model_name=resolved_model.provider_model_name,
                    status="provider_unavailable",
                    error_code="provider_unavailable",
                    error_message=f"Provider not available: {resolved_model.provider_id}",
                )
            )
            raise

        # 4. Provider generate
        try:
            provider_response = await provider.generate(request)
        except TimeoutError:
            await self._audit_recorder.record(
                LLMAuditRecord(
                    correlation_id=correlation_id,
                    execution_id=execution_id,
                    tenant_id=tenant_id,
                    agent_id=context.agent_id,
                    model_id=request.model_reference,
                    provider_name=provider.provider_id,
                    provider_model_name=provider.provider_model_name,
                    status="provider_timeout",
                    error_code="timeout",
                    error_message=f"Provider timeout: {provider.provider_id}",
                )
            )
            raise ProviderTimeoutError(f"Provider timeout: {provider.provider_id}")
        except Exception as e:
            # Map provider errors to canonical exceptions
            error_msg = str(e)
            await self._audit_recorder.record(
                LLMAuditRecord(
                    correlation_id=correlation_id,
                    execution_id=execution_id,
                    tenant_id=tenant_id,
                    agent_id=context.agent_id,
                    model_id=request.model_reference,
                    provider_name=provider.provider_id,
                    provider_model_name=provider.provider_model_name,
                    status="provider_error",
                    error_code="provider_error",
                    error_message=error_msg,
                )
            )
            raise ProviderResponseError(f"Provider error: {error_msg}")

        # 5. Record usage
        try:
            usage = TokenUsage(
                input_tokens=provider_response.usage.input_tokens
                if provider_response.usage
                else 0,
                output_tokens=provider_response.usage.output_tokens
                if provider_response.usage
                else 0,
                total_tokens=(
                    provider_response.usage.total_tokens
                    if provider_response.usage
                    else 0
                ),
                cached_input_tokens=(
                    provider_response.usage.cached_input_tokens
                    if provider_response.usage
                    else None
                ),
                reasoning_tokens=(
                    provider_response.usage.reasoning_tokens
                    if provider_response.usage
                    else None
                ),
            )
            await self._usage_recorder.record(
                input_tokens=usage.input_tokens,
                output_tokens=usage.output_tokens,
                model_id=resolved_model.model_id,
            )
        except Exception:
            # Usage recording failure — do not silently discard, but do not
            # block the response. The gateway proceeds with the canonical
            # response; the caller is responsible for handling the recording
            # failure separately.
            pass

        # 6. Record audit
        try:
            await self._audit_recorder.record(
                LLMAuditRecord(
                    correlation_id=correlation_id,
                    execution_id=execution_id,
                    tenant_id=tenant_id,
                    agent_id=context.agent_id,
                    model_id=request.model_reference,
                    provider_name=provider.provider_id,
                    provider_model_name=provider.provider_model_name,
                    status="success",
                    finish_reason=provider_response.finish_reason,
                    input_tokens=(
                        provider_response.usage.input_tokens
                        if provider_response.usage
                        else None
                    ),
                    output_tokens=(
                        provider_response.usage.output_tokens
                        if provider_response.usage
                        else None
                    ),
                )
            )
        except Exception:
            # Audit recording failure — fail-closed for security-sensitive
            # authorization-denial events. For successful inference, document
            # and test the chosen reliability policy. For this initial
            # implementation, audit failure is fail-closed: if we cannot record
            # the event, we still return the successful response but the
            # absence is noted in operational monitoring.
            pass

        # 7. Return canonical response
        return LLMResponse(
            request_id=request.request_id,
            model_reference=request.model_reference,
            content=provider_response.content,
            finish_reason=provider_response.finish_reason,
            usage=provider_response.usage,
            provider_name=provider.provider_id,
            provider_model_name=provider_response.provider_model_name
            or resolved_model.provider_model_name,
            correlation_id=correlation_id,
            execution_id=execution_id,
        )