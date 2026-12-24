from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal

from agent_fabric.core.llm.entities.model_pricing import ModelPricing
from agent_fabric.core.llm.value_objects.monetary_amount import MonetaryAmount


class PricingResolver:
    """Resolves the effective pricing for a model at a given point in time.

    Responsibilities:
    - Find the pricing version effective at the invocation time.
    - Handle missing pricing explicitly (return None rather than guessing).
    - Support historical pricing reproducibility.
    - Platform administrators manage pricing versions.

    Rules:
    - Use the pricing version effective at the invocation time.
    - Record the currency.
    - Keep raw token counts unchanged.
    - Mark costs as estimated where provider billing details are incomplete.
    - Never silently treat missing usage as zero.
    """

    def __init__(self, pricing_repository):
        """Initialize the pricing resolver.

        Args:
            pricing_repository: Repository for ModelPricing lookups.
        """
        self._pricing_repository = pricing_repository

    async def get_effective_pricing(
        self,
        *,
        model_id: UUID,
        check_time: datetime,
    ) -> ModelPricing | None:
        """Get the effective pricing for a model at a given time.

        Args:
            model_id: The model identifier.
            check_time: The time at which to check pricing effectiveness.

        Returns:
            The effective ModelPricing, or None if no pricing is configured
            for this model at this time.
        """
        # Search for pricing records for this model
        pricing_records = await self._pricing_repository.list_by_model(model_id)

        if not pricing_records:
            return None

        # Find the pricing record that is effective at check_time
        effective_pricing = None
        for record in pricing_records:
            if record.is_effective_at(check_time):
                # If multiple are effective, prefer the most recent version
                if (
                    effective_pricing is None
                    or record.pricing_version > effective_pricing.pricing_version
                ):
                    effective_pricing = record

        return effective_pricing

    async def get_pricing(self, pricing_id: UUID) -> ModelPricing | None:
        """Get a specific pricing version by ID.

        Args:
            pricing_id: The pricing version identifier.

        Returns:
            The ModelPricing, or None if not found.
        """
        return await self._pricing_repository.get_by_id(pricing_id)
