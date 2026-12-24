from dataclasses import dataclass
from decimal import Decimal
from typing import FrozenSet

from .model_capability import ModelCapability


@dataclass(frozen=True)
class ModelDefinition:
    """Immutable model description for gateway routing decisions."""

    model_id: str
    provider_id: str
    provider_model_name: str
    capabilities: FrozenSet[ModelCapability]
    context_window: int
    max_output_tokens: int
    input_price_per_million: Decimal | None
    output_price_per_million: Decimal | None

    def __post_init__(self) -> None:
        """Validate and normalize after initialization."""
        normalized_model_id = self.model_id.strip()
        if not normalized_model_id:
            raise ValueError("Model ID cannot be empty after stripping whitespace")
        # Frozen dataclass: use object.__setattr__ in __post_init__ is allowed
        object.__setattr__(self, "model_id", normalized_model_id)

        normalized_provider_id = self.provider_id.strip()
        if not normalized_provider_id:
            raise ValueError("Provider ID cannot be empty after stripping whitespace")
        object.__setattr__(self, "provider_id", normalized_provider_id)

        normalized_model_name = self.provider_model_name.strip()
        if not normalized_model_name:
            raise ValueError(
                "Provider model name cannot be empty after stripping whitespace"
            )
        object.__setattr__(self, "provider_model_name", normalized_model_name)

        if self.context_window <= 0:
            raise ValueError("Context window must be positive")
        object.__setattr__(self, "context_window", self.context_window)

        if self.max_output_tokens <= 0:
            raise ValueError("Max output tokens must be positive")
        object.__setattr__(self, "max_output_tokens", self.max_output_tokens)
