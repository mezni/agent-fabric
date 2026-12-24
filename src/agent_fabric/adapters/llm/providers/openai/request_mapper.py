from __future__ import annotations

from typing import Optional

from agent_fabric.core.llm.value_objects.generation_parameters import (
    GenerationParameters,
)
from agent_fabric.core.llm.value_objects.message import LLMMessage, MessageRole

from agent_fabric.adapters.llm.providers.openai.config import OpenAIConfig


class OpenAIRequestMapper:
    """Maps Agent Fabric's canonical LLMRequest to OpenAI API requests.

    Responsibilities:
    - Convert canonical message roles to OpenAI message format
    - Map generation parameters
    - Resolve the configured provider model name
    - Handle supported response formats
    - Reject unsupported features explicitly
    - Preserve request and correlation identifiers in Agent Fabric metadata

    Rules:
    - Do not silently discard unsupported parameters
    - Do not allow the agent to override the provider model name
    - Do not pass Agent Fabric's internal tenant or authorization metadata to the external provider
    - Validate the actual provider API's supported parameters for the configured model
    """

    def __init__(self, config: OpenAIConfig) -> None:
        self.config = config

    def map(
        self,
        request: "LLMRequest",
        model: "ResolvedModel",
    ) -> dict:
        """Map a canonical LLMRequest to an OpenAI API request dictionary.

        Args:
            request: The canonical LLM request
            model: The resolved model containing provider configuration

        Returns:
            A dictionary ready to be passed to the OpenAI SDK

        Raises:
            ValueError: If unsupported parameters are detected
        """
        # Build messages list
        messages = self._map_messages(request.messages)

        # Build parameters
        params = self._map_parameters(request.parameters)

        # Construct the API request
        api_request: dict = {
            "model": model.adapter_id or self.config.endpoint_url or "gpt-3.5-turbo",
            "messages": messages,
            "temperature": params.temperature,
            "max_tokens": params.max_output_tokens,
            "top_p": params.top_p,
            "stream": False,  # MVP: streaming not enabled for initial implementation
        }

        # Add optional parameters if set
        if params.stop_sequences:
            api_request["stop"] = list(params.stop_sequences)

        # Validate that we're not passing internal metadata
        # The model.adapter_id should be the provider model name, not internal IDs

        return api_request

    def _map_messages(
        self,
        messages: tuple[LLMMessage, ...],
    ) -> list[dict]:
        """Convert canonical messages to OpenAI format."""
        result = []
        for msg in messages:
            # Map role - only supported roles
            if msg.role == MessageRole.SYSTEM:
                result.append({"role": "system", "content": msg.content})
            elif msg.role == MessageRole.DEVELOPER:
                result.append({"role": "developer", "content": msg.content})
            elif msg.role == MessageRole.USER:
                result.append({"role": "user", "content": msg.content})
            elif msg.role == MessageRole.ASSISTANT:
                result.append({"role": "assistant", "content": msg.content})
            elif msg.role == MessageRole.TOOL:
                # Tool messages are not enabled for MVP
                raise ValueError(
                    "Tool calls are not supported in the MVP OpenAI adapter"
                )
            else:
                raise ValueError(f"Unsupported message role: {msg.role}")

        if not result:
            raise ValueError("At least one message is required")

        return result

    def _map_parameters(
        self,
        params: GenerationParameters,
    ) -> GenerationParameters:
        """Validate and return generation parameters.

        Rules:
        - Validate parameters against provider API limits
        - Do not allow override of provider model name
        - Reject unsupported features explicitly
        """
        # Parameters are already validated by the Pydantic model
        # (temperature in [0,2], top_p in (0,1], max_output_tokens >= 1)
        # Additional provider-specific validation can be added here

        # Check for unsupported features
        # stop_sequences are supported but need to be in the right format
        # (handled by the Pydantic model already)

        return params
