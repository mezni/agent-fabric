from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import UUID, uuid4
from decimal import Decimal

from agent_fabric.core.llm.value_objects.monetary_amount import MonetaryAmount


@dataclass
class BudgetReservation:
    """Reservation of budget capacity for a pending LLM invocation.

    Used to prevent concurrent requests from overspending the same budget.
    Atomic database updates or a dedicated reservation mechanism is required.

    Rules:
    - Estimate maximum possible request cost before invocation.
    - Reserve that amount atomically against the budget.
    - Execute provider call only if reservation succeeds.
    - Reconcile reservation against actual usage after completion.
    - Release unused reserved capacity.
    - Preserve reservation state if provider outcome is uncertain.

    Attributes:
        id: Unique reservation identifier.
        tenant_id: The tenant whose budget is being reserved.
        agent_id: The agent making the request.
        execution_id: The execution identifier.
        request_id: The logical request identifier.
        attempt_id: The provider attempt identifier.
        reserved_amount: The reserved monetary amount.
        reserved_at: When the reservation was made.
        expires_at: When the reservation expires if not used.
        status: Current reservation status.
    """

    id: UUID
    tenant_id: UUID
    agent_id: UUID
    execution_id: UUID
    request_id: UUID
    attempt_id: UUID
    reserved_amount: MonetaryAmount
    reserved_at: datetime
    expires_at: datetime
    status: str

    def __post_init__(self) -> None:
        """Validate the budget reservation."""
        valid_statuses = {"pending", "confirmed", "released", "expired", " reconciled"}
        if self.status not in valid_statuses:
            raise ValueError(
                f"status must be one of {valid_statuses}, got {self.status}"
            )

        # Ensure timestamps are timezone-aware
        if self.reserved_at.tzinfo is None:
            object.__setattr__(
                self, "reserved_at", self.reserved_at.replace(tzinfo=timezone.utc)
            )
        if self.expires_at.tzinfo is None:
            object.__setattr__(
                self, "expires_at", self.expires_at.replace(tzinfo=timezone.utc)
            )

        # Reserved amount must be non-negative
        if self.reserved_amount.value < 0:
            raise ValueError("reserved_amount must be non-negative")

        # Expires must be after reserved_at
        if self.expires_at <= self.reserved_at:
            raise ValueError("expires_at must be after reserved_at")
