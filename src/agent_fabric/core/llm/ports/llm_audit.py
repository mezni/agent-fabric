from __future__ import annotations

from typing import Protocol


class LLMAuditRecord:
    """A single audit record for an LLM invocation.

    Captures success/failure status without sensitive payloads. Used for
    security monitoring, compliance, and debugging.
    """

    def __init__(
        self,
        *,
        correlation_id: str,
        execution_id: str,
        tenant_id: str,
        agent_id: str,
        model_id: str,
        provider_name: str,
        provider_model_name: str,
        status: str,  # "success", "authorization_failure", "provider_error"
        finish_reason: str | None = None,
        input_tokens: int | None = None,
        output_tokens: int | None = None,
        error_code: str | None = None,
        error_message: str | None = None,
    ) -> None:
        self.correlation_id = correlation_id
        self.execution_id = execution_id
        self.tenant_id = tenant_id
        self.agent_id = agent_id
        self.model_id = model_id
        self.provider_name = provider_name
        self.provider_model_name = provider_model_name
        self.status = status
        self.finish_reason = finish_reason
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens
        self.error_code = error_code
        self.error_message = error_message


class LLMAuditRecorder(Protocol):
    """Port for recording LLM audit events.

    The gateway calls this after every generation attempt (successful or not).
    Audit records capture the execution context and outcome without sensitive
    prompt/completion data. The implementation may write to a monitoring system,
    database, or log sink.

    For security-sensitive authorization-denial events, audit failure is
    fail-closed (the event is logged/recorded even if the recording itself
    fails, to ensure the denial is not silently lost).
    """

    async def record(self, record: LLMAuditRecord) -> None:
        """Record an LLM audit event.

        Args:
            record: The audit record containing execution context and outcome.
        """
        ...
