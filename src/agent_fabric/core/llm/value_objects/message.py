from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class MessageRole(StrEnum):
    """Supported LLM message roles."""

    SYSTEM = "system"
    DEVELOPER = "developer"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class LLMMessage(BaseModel):
    """Canonical LLM message with strong validation."""

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
    )

    role: MessageRole
    content: str = Field(min_length=1)
    name: str | None = None
    tool_call_id: str | None = None
