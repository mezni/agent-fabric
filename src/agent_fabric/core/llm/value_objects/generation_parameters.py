from pydantic import BaseModel, ConfigDict, Field


class GenerationParameters(BaseModel):
    """Validated generation parameters for LLM calls."""

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
    )

    temperature: float = Field(default=0.2, ge=0.0, le=2.0)
    top_p: float = Field(default=1.0, gt=0.0, le=1.0)
    max_output_tokens: int = Field(default=2048, ge=1)
    stop_sequences: tuple[str, ...] = ()
