from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from agent_fabric.core.llm.value_objects.generation_parameters import (
    GenerationParameters,
)
from agent_fabric.core.llm.value_objects.message import LLMMessage, MessageRole


@dataclass
class OpenAIConfig:
    """OpenAI provider configuration stored in the Model Registry.

    Contains only non-secret values and credential references.
    Secret values are resolved at runtime through the CredentialResolver.
    """

    provider_key: str
    """Stable provider identifier used for registry lookup."""

    provider_type: str = "openai"
    """Provider type identifier."""

    status: str = "active"
    """Provider status (active, disabled, deprecated)."""

    endpoint_type: str = "default"
    """Endpoint type (default, configured, azure)."""

    endpoint_url: str | None = None
    """Custom endpoint URL if endpoint_type is configured."""

    timeout_seconds: float = 60.0
    """Request timeout in seconds."""

    credential_reference: str | None = None
    """Reference to the secret containing the API key."""

    # Supported capabilities for this provider
    supported_capabilities: tuple[str, ...] = field(
        default_factory=lambda: (
            "text_generation",
            "structured_output",
            "tool_calling",
            "streaming",
            "vision",
            "embeddings",
        )
    )
