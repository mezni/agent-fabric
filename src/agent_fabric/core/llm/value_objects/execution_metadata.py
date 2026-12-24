from pydantic import BaseModel, ConfigDict, Field


class ExecutionMetadata(BaseModel):
    """Execution metadata for observability and correlation."""

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
    )

    correlation_id: str
    execution_id: str
    invoked_at: str | None = None
    provider: str | None = None
    model: str | None = None
    request_path: str | None = None
