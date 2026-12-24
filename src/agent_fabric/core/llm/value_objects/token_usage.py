from pydantic import BaseModel, ConfigDict, Field, model_validator


class TokenUsage(BaseModel):
    """Normalized token usage across providers."""

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
    )

    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    total_tokens: int = Field(ge=0)
    cached_input_tokens: int | None = Field(default=None, ge=0)
    reasoning_tokens: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def _validate_total_tokens(self) -> "TokenUsage":
        """Ensure total_tokens == input_tokens + output_tokens."""
        expected_total = self.input_tokens + self.output_tokens
        if self.total_tokens != expected_total:
            raise ValueError(
                f"total_tokens ({self.total_tokens}) must equal "
                f"input_tokens ({self.input_tokens}) + output_tokens "
                f"({self.output_tokens}) = {expected_total}"
            )
        return self
