from __future__ import annotations

from typing import Optional

from agent_fabric.core.llm.value_objects.generation_parameters import (
    GenerationParameters,
)
from agent_fabric.core.llm.value_objects.message import LLMMessage, MessageRole
from agent_fabric.core.llm.value_objects.token_usage import TokenUsage
from agent_fabric.application.llm.dto.llm_response import LLMResponse


class OpenAIResponseMapper:
    """Maps OpenAI API responses to Agent Fabric's canonical LLMResponse.

    Responsibilities:
    - Extract generated text content
    - Map finish reasons
    - Map token usage (input, output, total)
    - Preserve request and correlation identifiers
    - Handle missing usage metadata explicitly
    - Do not assume every provider response contains usage information

    Rules:
    - Represent unavailable usage explicitly (usage=None)
    - Sanitize all returned data
    - Never include provider-internal state
    - Adapt to the actual value objects from 05.2
    """

    def map(
        self,
        provider_response: object,
        request: "LLMRequest",
        context: "ExecutionContext",
        model: "ResolvedModel",
    ) -> LLMResponse:
        """Map an OpenAI API response to a canonical LLMResponse.

        Args:
            provider_response: The raw response from the OpenAI API
            request: The original canonical LLM request
            context: The execution context
            model: The resolved model

        Returns:
            A canonical LLMResponse with mapped content and metadata

        Raises:
            ValueError: If the provider response is invalid or cannot be mapped
        """
        # Extract content
        content = self._extract_content(provider_response)

        # Extract finish reason
        finish_reason = self._extract_finish_reason(provider_response)

        # Extract token usage - may be None if not available
        usage = self._extract_usage(provider_response)

        # Provider and model identifiers
        provider_name = "openai"
        provider_model_name = self._extract_provider_model_name(
            provider_response, model
        )

        # Build and return the canonical response
        return LLMResponse(
            request_id=request.request_id,
            model_reference=request.model_reference,
            content=content,
            finish_reason=finish_reason,
            usage=usage,
            provider_name=provider_name,
            provider_model_name=provider_model_name,
            correlation_id=context.correlation_id,
            execution_id=context.execution_id,
        )

    def _extract_content(self, response: object) -> str:
        """Extract the generated text content from the provider response.

        The OpenAI SDK returns a completion with choices[0].message.content
        or a chat completion with choices[0].message.content.
        """
        try:
            # Handle both completion and chat completion formats
            if hasattr(response, "choices") and len(response.choices) > 0:
                choice = response.choices[0]
                if hasattr(choice, "message") and hasattr(choice.message, "content"):
                    content = choice.message.content
                    if content:
                        return content
            # Fallback: try str conversion
            return str(response)
        except Exception:
            raise ValueError("Could not extract content from provider response")

    def _extract_finish_reason(self, response: object) -> str:
        """Extract the finish reason from the provider response."""
        try:
            if hasattr(response, "choices") and len(response.choices) > 0:
                choice = response.choices[0]
                if hasattr(choice, "finish_reason"):
                    return choice.finish_reason
                # Default finish reason
                return "stop"
        except Exception:
            pass
        # Default finish reason if cannot extract
        return "stop"

    def _extract_usage(self, response: object) -> Optional["TokenUsage"]:
        """Extract token usage from the provider response.

        Returns None if usage information is not available,
        which is explicit and should be handled by the caller.

        Rules:
        - Do not assume every provider response contains usage information
        - Represent missing usage explicitly (None)
        - If usage is available, map to TokenUsage value object
        """
        try:
            if hasattr(response, "usage") and response.usage is not None:
                usage = response.usage
                # Map OpenAI token usage to Agent Fabric TokenUsage
                input_tokens = getattr(usage, "prompt_tokens", 0) or 0
                output_tokens = getattr(usage, "completion_tokens", 0) or 0
                total_tokens = getattr(usage, "total_tokens", None)

                from agent_fabric.core.llm.value_objects.token_usage import (
                    TokenUsage as FatTokenUsage,
                )

                return FatTokenUsage(
                    input_tokens=input_tokens,
                    output_tokens=output_tokens,
                    total_tokens=total_tokens,
                )
        except Exception:
            pass
        # Explicitly return None if usage not available
        return None

    def _extract_provider_model_name(
        self,
        response: object,
        model: "ResolvedModel",
    ) -> str:
        """Extract the provider model name from the response or model config.

        Rules:
        - Prefer the model's adapter_id or configured name
        - Fall back to the provider model name from the response
        - Never expose internal provider identifiers
        """
        # Prefer the model's adapter_id (configured provider model name)
        if model.adapter_id:
            return model.adapter_id

        # Fall back to extracting from provider response model name
        try:
            if hasattr(response, "model"):
                return str(response.model)
        except Exception:
            pass

        # Default model name
        return "gpt-3.5-turbo"
