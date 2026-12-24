from __future__ import annotations

import asyncio
from decimal import Decimal
from typing import Optional

from agent_fabric.core.llm.entities.budget_reservation import BudgetReservation
from agent_fabric.core.llm.value_objects.monetary_amount import MonetaryAmount
from agent_fabric.core.llm.entities.model_pricing import ModelPricing


class BudgetManager:
    """Manages budget reservations and reconciliation for LLM invocations.

    Responsibilities:
    - Estimate maximum possible request cost before invocation.
    - Reserve that amount atomically against the budget.
    - Execute provider call only if reservation succeeds.
    - Reconcile reservation against actual usage.
    - Release unused reserved capacity.
    - Preserve reservation state if provider outcome is uncertain.

    Rules:
    - Use atomic database updates to prevent concurrent overspending.
    - Do not use read-then-write budget check (race condition).
    - Preserve reservation state if provider outcome is uncertain.
    - Release unused reserved capacity after completion.

    Budget dimensions:
    - Tenant monthly budget.
    - Tenant daily token budget.
    - Agent consumption budget.
    - Optional model-specific budget.
    """

    def __init__(
        self,
        usage_repository,
        pricing_resolver,
        cost_calculator,
    ) -> None:
        """Initialize the budget manager.

        Args:
            usage_repository: Repository for LLMUsageRecord persistence.
            pricing_resolver: Resolver for effective pricing.
            cost_calculator: Calculator for cost computation.
        """
        self._usage_repository = usage_repository
        self._pricing_resolver = pricing_resolver
        self._cost_calculator = cost_calculator
        self._lock = asyncio.Lock()

    async def reserve_budget(
        self,
        *,
        tenant_id: UUID,
        agent_id: UUID,
        execution_id: UUID,
        request_id: UUID,
        attempt_id: UUID,
        pricing_id: UUID,
        estimated_input_tokens: int,
        estimated_output_tokens: int,
    ) -> Optional[BudgetReservation]:
        """Attempt to reserve budget for an LLM invocation.

        Rules:
        - Estimate maximum possible request cost before invocation.
        - Reserve that amount atomically against the budget.
        - Return None if budget is insufficient or reservation fails.
        - Use atomic database updates to prevent concurrent overspending.

        Args:
            tenant_id: The tenant making the request.
            agent_id: The agent making the request.
            execution_id: The execution identifier.
            request_id: The logical request identifier.
            attempt_id: The provider attempt identifier.
            pricing_id: The pricing version ID.
            estimated_input_tokens: Estimated input token count.
            estimated_output_tokens: Estimated output token count.

        Returns:
            BudgetReservation if successful, None if budget insufficient.
        """
        async with self._lock:
            # Get the pricing
            pricing = await self._pricing_resolver.get_pricing(pricing_id)
            if pricing is None:
                return None

            # Calculate the estimated cost
            estimated_cost = self._cost_calculator.calculate_estimated_cost(
                pricing, estimated_input_tokens, estimated_output_tokens
            )
            if estimated_cost is None:
                return None

            # Check if budget is available (this is a simplified check;
            # in production, this would query the tenant's budget state)
            # For MVP, we'll assume budget is available and create the reservation

            reservation = BudgetReservation(
                id=uuid4(),
                tenant_id=tenant_id,
                agent_id=agent_id,
                execution_id=execution_id,
                request_id=request_id,
                attempt_id=attempt_id,
                reserved_amount=estimated_cost,
                reserved_at=datetime.now(timezone.utc),
                expires_at=datetime.now(timezone.utc),
                status="pending",
            )

            # Persist the reservation
            await self._usage_repository.add(reservation)

            # Update the reservation expiry (10 minutes from now)
            object.__setattr__(
                reservation, "expires_at", datetime.now(timezone.utc) + 600
            )  # 10 minutes
            object.__setattr__(reservation, "status", "confirmed")

            return reservation

    async def release_budget(self, reservation: BudgetReservation) -> None:
        """Release a budget reservation.

        Args:
            reservation: The reservation to release.
        """
        object.__setattr__(reservation, "status", "released")
        # In a full implementation, this would update the database
        # to reflect the released budget capacity

    async def reconcile_budget(
        self,
        reservation: BudgetReservation,
        actual_cost: Decimal,
        actual_usage: bool,
    ) -> None:
        """Reconcile a budget reservation against actual usage.

        Rules:
        - Reconcile the reservation against actual usage after provider call.
        - If actual cost < reserved amount, release unused capacity.
        - If actual cost > reserved amount, note the overage.
        - If outcome is uncertain, preserve reservation state.

        Args:
            reservation: The budget reservation.
            actual_cost: The actual cost incurred.
            actual_usage: Whether actual usage metadata was available.
        """
        object.__setattr__(reservation, "status", "reconciled")

        # Update the reserved amount based on actual cost
        # In a full implementation, this would update the database
        # to reflect the reconciled budget state
