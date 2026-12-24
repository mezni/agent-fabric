from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from agent_fabric.core.llm.value_objects.message import LLMMessage
from agent_fabric.core.llm.value_objects.generation_parameters import (
    GenerationParameters,
)


class LLMRequest(BaseModel):
    """Canonical LLM request sent through the gateway.

    This is the stable contract between the application layer and
    provider adapters. No provider-specific types leak through this boundary.
    """

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
    )

    request_id: UUID
    tenant_id: UUID
    agent_id: UUID

    model_reference: str
    messages: tuple[LLMMessage, ...]

    parameters: GenerationParameters = Field(default_factory=GenerationParameters)

    correlation_id: UUID
    execution_id: UUID
