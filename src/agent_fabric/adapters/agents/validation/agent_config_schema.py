from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)


Slug = Annotated[
    str,
    StringConstraints(
        min_length=1,
        max_length=63,
        pattern=r"^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$",
    ),
]

CapabilityCode = Annotated[
    str,
    StringConstraints(
        min_length=3,
        max_length=150,
        pattern=r"^[a-z][a-z0-9_-]*(?:\.[a-z][a-z0-9_-]*)+$",
    ),
]

ProviderCode = Annotated[
    str,
    StringConstraints(
        min_length=2,
        max_length=80,
        pattern=r"^[a-z][a-z0-9_-]*$",
    ),
]


class StrictConfigModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        str_strip_whitespace=True,
    )


class AgentModelConfig(StrictConfigModel):
    provider: ProviderCode
    model: str = Field(min_length=1, max_length=150)
    temperature: float = Field(default=0.1, ge=0.0, le=2.0)
    max_tokens: int | None = Field(default=None, strict=True, ge=1, le=200_000)


class AgentInstructions(StrictConfigModel):
    system: str = Field(min_length=1, max_length=20_000)


class AgentCapabilities(StrictConfigModel):
    tools: tuple[CapabilityCode, ...] = Field(
        default_factory=tuple,
        max_length=100,
    )


class AgentExecutionConfig(StrictConfigModel):
    max_iterations: int = Field(default=10, strict=True, ge=1, le=50)
    timeout_seconds: int = Field(default=300, strict=True, ge=1, le=3600)


class AgentSecurityConfig(StrictConfigModel):
    approval_required: tuple[CapabilityCode, ...] = Field(
        default_factory=tuple,
        max_length=100,
    )


class AgentConfig(StrictConfigModel):
    name: str = Field(min_length=1, max_length=150)
    slug: Slug
    description: str = Field(default="", max_length=2000)
    model: AgentModelConfig
    instructions: AgentInstructions
    capabilities: AgentCapabilities = Field(
        default_factory=AgentCapabilities,
    )
    execution: AgentExecutionConfig = Field(
        default_factory=AgentExecutionConfig,
    )
    security: AgentSecurityConfig = Field(
        default_factory=AgentSecurityConfig,
    )

    @model_validator(mode="after")
    def validate_approval_requirements(self) -> "AgentConfig":
        declared = set(self.capabilities.tools)
        required = set(self.security.approval_required)

        undeclared = required - declared

        if undeclared:
            names = ", ".join(sorted(undeclared))
            raise ValueError(
                f"Approval requirements must also be declared as capabilities: {names}"
            )

        return self


class AgentConfigDocument(StrictConfigModel):
    api_version: Literal["agent-fabric/v1"]
    agent: AgentConfig
