from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class AgentCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    configuration: dict[str, Any]


class AgentDraftUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    configuration: dict[str, Any]
    expected_revision: int = Field(ge=1)


class AgentPublishRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    expected_revision: int = Field(ge=1)


class AgentResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    name: str
    slug: str
    description: str
    status: str
    created_at: str
    updated_at: str


class AgentDraftResponse(BaseModel):
    agent_id: UUID
    revision: int
    configuration: dict[str, Any]
    based_on_version: int | None


class AgentVersionResponse(BaseModel):
    id: UUID
    agent_id: UUID
    tenant_id: UUID
    version: int
    checksum: str
    configuration: dict[str, Any]
    published_at: str


class AgentListResponse(BaseModel):
    items: list[AgentResponse]
    total: int
    offset: int
    limit: int


class AgentImportResponse(BaseModel):
    agent: AgentResponse
    draft: AgentDraftResponse


class AgentExportResponse(BaseModel):
    format: str
    content: str
