from __future__ import annotations

from datetime import datetime
from uuid import UUID

from agent_fabric.core.llm.value_objects.model_status import ModelStatus


class LogicalModel:
    """Represents a provider-independent model reference used by Agent Definitions.

    Initially, uses one logical model reference per target model. Multi-provider
    fallback routing is added later through an explicit routing model.
    """

    def __init__(
        self,
        *,
        id: UUID,
        reference: str,
        display_name: str,
        description: str | None = None,
        model_id: UUID | None = None,
        status: ModelStatus = ModelStatus.ACTIVE,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
    ) -> None:
        self.id = id
        self.reference = reference
        self.display_name = display_name
        self.description = description
        self.model_id = model_id
        self.status = status
        self.created_at = created_at or datetime.now(datetime.UTC)
        self.updated_at = updated_at or datetime.now(datetime.UTC)
