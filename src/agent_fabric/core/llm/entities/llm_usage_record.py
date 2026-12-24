from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4
from decimal import Decimal

from agent_fabric.core.llm.value_objects.token_usage import TokenUsage
from agent_fabric.core.llm.value_objects.monetary_amount import MonetaryAmount


@dataclass(frozen=True)
class LLMUsageRecord:
    """Usage record for a single LLM provider attempt.

    Each logical request may contain multiple provider attempts.
    Each provider attempt must be recorded separately with a unique attempt_id.
    Retries must not be counted as separate logical user requests.
    Only actual provider invocations count as attempts.

    Statuses:
    - succeeded: Provider invocation completed successfully
    - failed: Provider invocation failed
    - timed_out: Provider invocation timed out
    - cancelled: Request was cancelled
    - usage_unavailable: Usage metadata not returned by provider
    """

    id: UUID
    request_id: UUID
    attempt_id: UUID

    tenant_id: UUID
    agent_id: UUID
    execution_id: UUID
    correlation_id: UUID

    provider_id: UUID
    model_id: UUID
    logical_model_reference: str

    input_tokens: int | None
    output_tokens: int | None
    total_tokens: int | None

    status: str
    started_at: datetime
    completed_at: datetime | None

    estimated_cost: MonetaryAmount | None = None
    currency: str = "USD"

    def __post_init__(self) -> None:
        """Validate the usage record."""
        valid_statuses = {
            "succeeded",
            "failed",
            "timed_out",
            "cancelled",
            "usage_unavailable",
        }
        if self.status not in valid_statuses:
            raise ValueError(
                f"status must be one of {valid_statuses}, got {self.status}"
            )

        # Ensure timestamps are timezone-aware
        if self.started_at.tzinfo is None:
            object.__setattr__(
                self, "started_at", self.started_at.replace(tzinfo=timezone.utc)
            )

        if self.completed_at is not None and self.completed_at.tzinfo is None:
            object.__setattr__(
                self, "completed_at", self.completed_at.replace(tzinfo=timezone.utc)
            )

        # Token constraints
        if self.input_tokens is not None and self.input_tokens < 0:
            raise ValueError("input_tokens must be non-negative")
        if self.output_tokens is not None and self.output_tokens < 0:
            raise ValueError("output_tokens must be non-negative")
        if self.total_tokens is not None and self.total_tokens < 0:
            raise ValueError("total_tokens must be non-negative")

        # If total_tokens is provided, it should equal input + output
        if self.total_tokens is not None:
            if self.input_tokens is None or self.output_tokens is None:
                raise ValueError(
                    "total_tokens provided but input_tokens or output_tokens is None"
                )
            if self.total_tokens != self.input_tokens + self.output_tokens:
                # Don't auto-correct, just note the discrepancy
                # The raw counts should remain unchanged
                pass

        # Usage unavailable should be distinct from zero usage
        if self.status == "usage_unavailable":
            # usage_tokens may be None even if status is not usage_unavailable
            pass

        # Ensure estimated_cost is a MonetaryAmount or None
        if self.estimated_cost is not None:
            if not isinstance(self.estimated_cost, MonetaryAmount):
                raise TypeError("estimated_cost must be a MonetaryAmount or None")

        # Ensure currency is a non-empty string
        if self.currency == "":
            object.__setattr__(self, "currency", "USD")

    @classmethod
    def create_succeeded(
        cls,
        *,
        request_id: UUID,
        attempt_id: UUID,
        tenant_id: UUID,
        agent_id: UUID,
        execution_id: UUID,
        correlation_id: UUID,
        provider_id: UUID,
        model_id: UUID,
        logical_model_reference: str,
        token_usage: TokenUsage,
        started_at: datetime,
    ) -> "LLMUsageRecord":
        """Create a usage record for a successful invocation."""
        record = cls(
            id=uuid4(),
            request_id=request_id,
            attempt_id=attempt_id,
            tenant_id=tenant_id,
            agent_id=agent_id,
            execution_id=execution_id,
            correlation_id=correlation_id,
            provider_id=provider_id,
            model_id=model_id,
            logical_model_reference=logical_model_reference,
            input_tokens=token_usage.input_tokens,
            output_tokens=token_usage.output_tokens,
            total_tokens=token_usage.total_tokens,
            status="succeeded",
            started_at=started_at,
            completed_at=datetime.now(timezone.utc),
        )
        # Set estimated cost and currency
        object.__setattr__(record, "estimated_cost", None)
        object.__setattr__(record, "currency", "USD")
        return record

    @classmethod
    def create_failed(
        cls,
        *,
        request_id: UUID,
        attempt_id: UUID,
        tenant_id: UUID,
        agent_id: UUID,
        execution_id: UUID,
        correlation_id: UUID,
        provider_id: UUID,
        model_id: UUID,
        logical_model_reference: str,
        started_at: datetime,
    ) -> "LLMUsageRecord":
        """Create a usage record for a failed invocation."""
        record = cls(
            id=uuid4(),
            request_id=request_id,
            attempt_id=attempt_id,
            tenant_id=tenant_id,
            agent_id=agent_id,
            execution_id=execution_id,
            correlation_id=correlation_id,
            provider_id=provider_id,
            model_id=model_id,
            logical_model_reference=logical_model_reference,
            input_tokens=None,
            output_tokens=None,
            total_tokens=None,
            status="failed",
            started_at=started_at,
            completed_at=None,
        )
        # Set estimated cost and currency
        object.__setattr__(record, "estimated_cost", None)
        object.__setattr__(record, "currency", "USD")
        return record

    @classmethod
    def create_timed_out(
        cls,
        *,
        request_id: UUID,
        attempt_id: UUID,
        tenant_id: UUID,
        agent_id: UUID,
        execution_id: UUID,
        correlation_id: UUID,
        provider_id: UUID,
        model_id: UUID,
        logical_model_reference: str,
        started_at: datetime,
    ) -> "LLMUsageRecord":
        """Create a usage record for a timed-out invocation."""
        record = cls(
            id=uuid4(),
            request_id=request_id,
            attempt_id=attempt_id,
            tenant_id=tenant_id,
            agent_id=agent_id,
            execution_id=execution_id,
            correlation_id=correlation_id,
            provider_id=provider_id,
            model_id=model_id,
            logical_model_reference=logical_model_reference,
            input_tokens=None,
            output_tokens=None,
            total_tokens=None,
            status="timed_out",
            started_at=started_at,
            completed_at=None,
        )
        # Set estimated cost and currency
        object.__setattr__(record, "estimated_cost", None)
        object.__setattr__(record, "currency", "USD")
        return record

    @classmethod
    def create_usage_unavailable(
        cls,
        *,
        request_id: UUID,
        attempt_id: UUID,
        tenant_id: UUID,
        agent_id: UUID,
        execution_id: UUID,
        correlation_id: UUID,
        provider_id: UUID,
        model_id: UUID,
        logical_model_reference: str,
        started_at: datetime,
    ) -> "LLMUsageRecord":
        """Create a usage record when provider returns no usage metadata."""
        record = cls(
            id=uuid4(),
            request_id=request_id,
            attempt_id=attempt_id,
            tenant_id=tenant_id,
            agent_id=agent_id,
            execution_id=execution_id,
            correlation_id=correlation_id,
            provider_id=provider_id,
            model_id=model_id,
            logical_model_reference=logical_model_reference,
            input_tokens=None,
            output_tokens=None,
            total_tokens=None,
            status="usage_unavailable",
            started_at=started_at,
            completed_at=None,
        )
        # Set estimated cost and currency
        object.__setattr__(record, "estimated_cost", None)
        object.__setattr__(record, "currency", "USD")
        return record
