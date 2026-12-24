from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP

from agent_fabric.core.llm.entities.model_pricing import ModelPricing
from agent_fabric.core.llm.value_objects.monetary_amount import MonetaryAmount


class CostCalculator:
    """Calculates the cost of LLM usage based on pricing configuration.

    Requirements:
    - Use Decimal, never binary floating-point arithmetic.
    - Use the pricing version effective at the invocation time.
    - Record the currency.
    - Define rounding policy explicitly.
    - Keep raw token counts unchanged.
    - Mark costs as estimated where provider billing details are incomplete.

    Cost formula for a simple text model:
    Cost = (InputTokens × InputPricePerMillion) / 1,000,000
         + (OutputTokens × OutputPricePerMillion) / 1,000,000
    """

    # Rounding policy: round to 6 decimal places
    _ROUNDING_POLICY = Decimal("0.000001")
    _ROUNDING_MODE = ROUND_HALF_UP

    def calculate_cost(
        self,
        pricing: ModelPricing,
        input_tokens: int,
        output_tokens: int,
    ) -> MonetaryAmount:
        """Calculate the cost for given token counts using the provided pricing.

        Args:
            pricing: The ModelPricing to use for calculation.
            input_tokens: Number of input tokens.
            output_tokens: Number of output tokens.

        Returns:
            MonetaryAmount with the calculated cost and currency.
        """
        # Use Decimal arithmetic
        input_cost = (
            Decimal(input_tokens) * pricing.input_price_per_million
        ) / Decimal("1000000")
        output_cost = (
            Decimal(output_tokens) * pricing.output_price_per_million
        ) / Decimal("1000000")
        total_cost = input_cost + output_cost

        # Apply rounding policy
        total_cost = total_cost.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)

        return MonetaryAmount(value=total_cost, currency=pricing.currency)

    def calculate_estimated_cost(
        self,
        pricing: ModelPricing | None,
        input_tokens: int | None,
        output_tokens: int | None,
    ) -> MonetaryAmount | None:
        """Calculate an estimated cost, returning None if pricing or tokens are missing.

        Args:
            pricing: The ModelPricing, or None.
            input_tokens: Input token count, or None.
            output_tokens: Output token count, or None.

        Returns:
            MonetaryAmount with estimated cost, or None if calculation impossible.
        """
        if pricing is None or input_tokens is None or output_tokens is None:
            return None

        return self.calculate_cost(pricing, input_tokens, output_tokens)
