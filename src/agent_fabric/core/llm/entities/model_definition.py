from __future__ import annotations

from datetime import datetime
from uuid import UUID

from agent_fabric.core.llm.value_objects.model_status import ModelStatus
from agent_fabric.core.llm.value_objects.model_capabilities import ModelCapability


class ModelDefinition:
    """Represents an individual model available through a provider.

    Validates that max_output_tokens does not exceed context_window.
    """

    def __init__(
        self,
        *,
        id: UUID,
        provider_id: UUID,
        model_key: str,
        provider_model_name: str,
        display_name: str,
        capabilities: set[ModelCapability],
        context_window: int,
        max_output_tokens: int,
        status: ModelStatus = ModelStatus.ACTIVE,
        description: str | None = None,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
    ) -> None:
        self.id = id
        self.provider_id = provider_id
        self.model_key = model_key
        self.provider_model_name = provider_model_name
        self.display_name = display_name
        self.capabilities = capabilities
        self.context_window = context_window
        self.max_output_tokens = max_output_tokens
        self.status = status
        self.description = description
        self.created_at = created_at or datetime.now(datetime.UTC)
        self.updated_at = updated_at or datetime.now(datetime.UTC)

        if max_output_tokens > context_window:
            raise ValueError(
                f"max_output_tokens ({max_output_tokens}) cannot exceed "
                f"context_window ({context_window})"
            )
