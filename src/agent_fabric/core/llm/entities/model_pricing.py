from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import UUID, uuid4
from decimal import Decimal

from agent_fabric.core.llm.value_objects.usage_status import UsageStatus


@dataclass(frozen=True)
class ModelPricing:
    """Versioned pricing for a model.

    Pricing is independent from model definitions because prices can change
    while historical usage must remain reproducible.

    Attributes:
        id: Unique pricing version identifier.
        model_id: The model this pricing applies to.
        input_price_per_million: Cost per million input tokens.
        output_price_per_million: Cost per million output tokens.
        currency: Currency code (e.g., "USD").
        effective_from: When this pricing becomes effective.
        effective_until: When this pricing expires (None = ongoing).
        pricing_version: Version number for auditing.
    """

    id: UUID
    model_id: UUID
    input_price_per_million: Decimal
    output_price_per_million: Decimal
    currency: str
    effective_from: datetime
    effective_until: datetime | None
    pricing_version: int

    def __post_init__(self) -> None:
        """Validate the pricing entity."""
        if self.input_price_per_million < 0:
            raise ValueError("input_price_per_million must be non-negative")
        if self.output_price_per_million < 0:
            raise ValueError("output_price_per_million must be non-negative")
        if self.currency == "":
            raise ValueError("currency must not be empty")
        if self.effective_from.tzinfo is None:
            object.__setattr__(
                self, "effective_from", self.effective_from.replace(tzinfo=timezone.utc)
            )
        if self.effective_until is not None and self.effective_until.tzinfo is None:
            object.__setattr__(
                self,
                "effective_until",
                self.effective_until.replace(tzinfo=timezone.utc),
            )
        if (
            self.effective_until is not None
            and self.effective_from > self.effective_until
        ):
            raise ValueError("effective_from must be before effective_until")
        if self.pricing_version < 1:
            raise ValueError("pricing_version must be >= 1")

    def is_effective_at(self, check_time: datetime) -> bool:
        """Check if this pricing is effective at the given time."""
        if check_time.tzinfo is None:
            check_time = check_time.replace(tzinfo=timezone.utc)

        if self.effective_from > check_time:
            return False
        if self.effective_until is not None and self.effective_until < check_time:
            return False
        return True

    def calculate_cost(
        self,
        input_tokens: int,
        output_tokens: int,
    ) -> Decimal:
        """Calculate the cost for given token counts.

        Uses Decimal arithmetic to avoid floating-point precision issues.

        Returns:
            Total cost as Decimal, rounded to 6 decimal places.
        """
        input_cost = (Decimal(input_tokens) * self.input_price_per_million) / Decimal(
            "1000000"
        )
        output_cost = (
            Decimal(output_tokens) * self.output_price_per_million
        ) / Decimal("1000000")
        total_cost = input_cost + output_cost
        # Round to 6 decimal places
        return total_cost.quantize(Decimal("0.000001"))
