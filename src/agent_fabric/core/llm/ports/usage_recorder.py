from __future__ import annotations

from typing import Protocol


class TokenUsage:
    """Normalized token usage representation."""

    def __init__(
        self,
        *,
        input_tokens: int,
        output_tokens: int,
        total_tokens: int,
        cached_input_tokens: int | None = None,
        reasoning_tokens: int | None = None,
    ) -> None:
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens
        self.total_tokens = total_tokens
        self.cached_input_tokens = cached_input_tokens
        self.reasoning_tokens = reasoning_tokens


class UsageRecorder(Protocol):
    """Port for recording LLM token usage after a successful generation.

    The gateway calls this after receiving a response from the provider
    adapter. The implementation may persist usage data for billing, monitoring,
    and quota tracking.
    """

    async def record(
        self, *, input_tokens: int, output_tokens: int, model_id: str
    ) -> None:
        """Record token usage for a completed LLM generation.

        Args:
            input_tokens: Number of input tokens consumed.
            output_tokens: Number of output tokens generated.
            model_id: The model identifier that processed the request.
        """
        ...
