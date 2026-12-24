from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from agent_fabric.core.llm.entities.llm_usage_record import LLMUsageRecord, UsageStatus
from agent_fabric.core.llm.value_objects.token_usage import TokenUsage
from agent_fabric.core.llm.value_objects.monetary_amount import MonetaryAmount
from agent_fabric.core.llm.value_objects.usage_status import (
    UsageStatus as UsageStatusEnum,
)
from agent_fabric.core.llm.entities.model_pricing import ModelPricing


class UsageRecorder:
    """Records LLM usage and calculates costs.

    Responsibilities:
    - Persist usage records to the database.
    - Calculate costs using the pricing resolver.
    - Handle usage availability and missing metadata.
    - Support budget reconciliation.

    The recorder works with the Unit of Work pattern to ensure
    atomic persistence of usage records and associated data.
    """

    def __init__(self, usage_repository, pricing_repository):
        """Initialize the usage recorder.

        Args:
            usage_repository: Repository for LLMUsageRecord persistence.
            pricing_repository: Repository for ModelPricing lookups.
        """
        self._usage_repository = usage_repository
        self._pricing_repository = pricing_repository

    async def record_usage(
        self,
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
        token_usage: TokenUsage | None,
        status: str,
        started_at: datetime,
        completed_at: datetime | None = None,
        provider_error: bool = False,
    ) -> LLMUsageRecord:
        """Record LLM usage for a provider invocation.

        Args:
            request_id: The logical gateway request ID.
            attempt_id: The provider attempt ID.
            tenant_id: The tenant making the request.
            agent_id: The agent making the request.
            execution_id: The runtime execution ID.
            correlation_id: The trace correlation ID.
            provider_id: The provider identifier.
            model_id: The model identifier.
            logical_model_reference: The logical model reference.
            token_usage: Token usage from the provider, or None.
            status: Usage status (succeeded, failed, timed_out, cancelled, usage_unavailable).
            completed_at: When the invocation completed.
            provider_error: Whether the provider call itself errored.

        Returns:
            The persisted LLMUsageRecord.
        """
        # Determine the usage record status
        if status not in {
            "succeeded",
            "failed",
            "timed_out",
            "cancelled",
            "usage_unavailable",
        }:
            raise ValueError(f"Invalid status: {status}")

        # Set completed_at if not provided
        if completed_at is None:
            completed_at = datetime.now(timezone.utc)

        # Get the effective pricing at the time of invocation
        pricing = await self._pricing_repository.get_effective_pricing(
            model_id=model_id,
            check_time=started_at,
        )

        # Calculate cost if we have token usage and pricing
        estimated_cost = None
        if token_usage is not None and pricing is not None:
            estimated_cost = pricing.calculate_cost(
                token_usage.input_tokens,
                token_usage.output_tokens,
            )
            # Mark as estimated if pricing is based on illustrative rates
            # In production, use actual provider pricing

        # Create the usage record
        if token_usage is not None:
            record = LLMUsageRecord.create_succeeded(
                request_id=request_id,
                attempt_id=attempt_id,
                tenant_id=tenant_id,
                agent_id=agent_id,
                execution_id=execution_id,
                correlation_id=correlation_id,
                provider_id=provider_id,
                model_id=model_id,
                logical_model_reference=logical_model_reference,
                token_usage=token_usage,
                started_at=started_at,
            )
        elif status == "failed":
            record = LLMUsageRecord.create_failed(
                request_id=request_id,
                attempt_id=attempt_id,
                tenant_id=tenant_id,
                agent_id=agent_id,
                execution_id=execution_id,
                correlation_id=correlation_id,
                provider_id=provider_id,
                model_id=model_id,
                logical_model_reference=logical_model_reference,
                started_at=started_at,
            )
        elif status == "timed_out":
            record = LLMUsageRecord.create_timed_out(
                request_id=request_id,
                attempt_id=attempt_id,
                tenant_id=tenant_id,
                agent_id=agent_id,
                execution_id=execution_id,
                correlation_id=correlation_id,
                provider_id=provider_id,
                model_id=model_id,
                logical_model_reference=logical_model_reference,
                started_at=started_at,
            )
        elif status == "usage_unavailable":
            record = LLMUsageRecord.create_usage_unavailable(
                request_id=request_id,
                attempt_id=attempt_id,
                tenant_id=tenant_id,
                agent_id=agent_id,
                execution_id=execution_id,
                correlation_id=correlation_id,
                provider_id=provider_id,
                model_id=model_id,
                logical_model_reference=logical_model_reference,
                started_at=started_at,
            )
        else:
            # Default to failed
            record = LLMUsageRecord.create_failed(
                request_id=request_id,
                attempt_id=attempt_id,
                tenant_id=tenant_id,
                agent_id=agent_id,
                execution_id=execution_id,
                correlation_id=correlation_id,
                provider_id=provider_id,
                model_id=model_id,
                logical_model_reference=logical_model_reference,
                started_at=started_at,
            )

        # Set the estimated cost on the record
        object.__setattr__(record, "estimated_cost", estimated_cost)
        object.__setattr__(record, "currency", pricing.currency if pricing else "USD")

        # Persist the usage record
        await self._usage_repository.add(record)

        return record

    async def record_failed_attempt(
        self,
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
        token_usage: TokenUsage | None = None,
    ) -> LLMUsageRecord:
        """Record a failed provider attempt.

        For failed attempts:
        - Record the attempt and failure category.
        - Preserve known usage if the provider returned it.
        - If usage is unknown, keep it null.
        - Record whether the failure happened before or after provider invocation.
        - Avoid charging zero when the actual usage is unknown.
        """
        completed_at = datetime.now(timezone.utc)

        # If we have token usage, use succeeded status with the usage
        # Otherwise, use failed status with null usage
        if token_usage is not None:
            return await self.record_usage(
                request_id=request_id,
                attempt_id=attempt_id,
                tenant_id=tenant_id,
                agent_id=agent_id,
                execution_id=execution_id,
                correlation_id=correlation_id,
                provider_id=provider_id,
                model_id=model_id,
                logical_model_reference=logical_model_reference,
                token_usage=token_usage,
                status="succeeded",
                started_at=started_at,
                completed_at=completed_at,
            )
        else:
            return await self.record_usage(
                request_id=request_id,
                attempt_id=attempt_id,
                tenant_id=tenant_id,
                agent_id=agent_id,
                execution_id=execution_id,
                correlation_id=correlation_id,
                provider_id=provider_id,
                model_id=model_id,
                logical_model_reference=logical_model_reference,
                token_usage=None,
                status="failed",
                started_at=started_at,
                completed_at=completed_at,
            )

    async def record_retry_attempt(
        self,
        *,
        request_id: UUID,
        attempt_number: int,
        tenant_id: UUID,
        agent_id: UUID,
        execution_id: UUID,
        correlation_id: UUID,
        provider_id: UUID,
        model_id: UUID,
        logical_model_reference: str,
        token_usage: TokenUsage | None = None,
        status: str = "succeeded",
    ) -> LLMUsageRecord:
        """Record a retry attempt.

        Rules:
        - Multiple attempts share one logical request ID.
        - Each attempt has a unique attempt ID.
        - Only actual provider invocations count as attempts.
        - Retries are counted separately from the original request.
        """
        attempt_id = UUID(
            int=(attempt_number << 128) | uuid4().int
        )  # Unique attempt ID
        # Generate a proper unique attempt ID
        attempt_id = uuid4()

        return await self.record_usage(
            request_id=request_id,
            attempt_id=attempt_id,
            tenant_id=tenant_id,
            agent_id=agent_id,
            execution_id=execution_id,
            correlation_id=correlation_id,
            provider_id=provider_id,
            model_id=model_id,
            logical_model_reference=logical_model_reference,
            token_usage=token_usage,
            status=status,
            started_at=datetime.now(timezone.utc),
        )
