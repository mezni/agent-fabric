from uuid import UUID
from pydantic import BaseModel, ConfigDict


class LLMResponse(BaseModel):
    """Canonical LLM response mapped from provider adapter output.

    The provider adapter is responsible for mapping its raw response
    into this representation. No raw SDK objects leak to the runtime.
    """

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
    )

    request_id: UUID
    model_reference: str

    content: str
    finish_reason: str

    usage: "TokenUsage | None" = None

    provider_name: str
    provider_model_name: str

    correlation_id: UUID
    execution_id: UUID
