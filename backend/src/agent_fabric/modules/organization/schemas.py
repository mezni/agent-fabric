"""Pydantic schemas for the organizational domain."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from agent_fabric.modules.organization.models import (
    ClientStatus,
    EnvironmentStatus,
    EnvironmentType,
    UserStatus,
    WorkspaceMembershipStatus,
    WorkspaceRole,
    WorkspaceStatus,
)


class SchemaBase(BaseModel):
    """Common API schema configuration."""

    model_config = ConfigDict(
        from_attributes=True,
        extra="forbid",
        str_strip_whitespace=True,
    )


# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------


class ClientCreate(SchemaBase):
    name: str = Field(min_length=1, max_length=200)
    slug: str = Field(min_length=1, max_length=100)


class ClientUpdate(SchemaBase):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    slug: str | None = Field(default=None, min_length=1, max_length=100)
    status: ClientStatus | None = None


class ClientRead(SchemaBase):
    id: UUID
    name: str
    slug: str
    status: ClientStatus
    created_at: datetime
    updated_at: datetime


# ---------------------------------------------------------------------------
# Environment
# ---------------------------------------------------------------------------


class EnvironmentCreate(SchemaBase):
    name: str = Field(min_length=1, max_length=100)
    type: EnvironmentType


class EnvironmentUpdate(SchemaBase):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    status: EnvironmentStatus | None = None


class EnvironmentRead(SchemaBase):
    id: UUID
    client_id: UUID
    name: str
    type: EnvironmentType
    status: EnvironmentStatus
    created_at: datetime
    updated_at: datetime


# ---------------------------------------------------------------------------
# Workspace
# ---------------------------------------------------------------------------


class WorkspaceCreate(SchemaBase):
    name: str = Field(min_length=1, max_length=200)
    slug: str = Field(min_length=1, max_length=100)


class WorkspaceUpdate(SchemaBase):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    slug: str | None = Field(default=None, min_length=1, max_length=100)
    status: WorkspaceStatus | None = None


class WorkspaceRead(SchemaBase):
    id: UUID
    client_id: UUID
    environment_id: UUID
    name: str
    slug: str
    status: WorkspaceStatus
    created_at: datetime
    updated_at: datetime


# ---------------------------------------------------------------------------
# User
# ---------------------------------------------------------------------------


class UserCreate(SchemaBase):
    email: EmailStr
    display_name: str = Field(min_length=1, max_length=200)


class UserUpdate(SchemaBase):
    email: EmailStr | None = None
    display_name: str | None = Field(default=None, min_length=1, max_length=200)
    status: UserStatus | None = None


class UserRead(SchemaBase):
    id: UUID
    email: EmailStr
    display_name: str
    status: UserStatus
    created_at: datetime
    updated_at: datetime


# ---------------------------------------------------------------------------
# Workspace membership
# ---------------------------------------------------------------------------


class WorkspaceMembershipCreate(SchemaBase):
    user_id: UUID
    role: WorkspaceRole = WorkspaceRole.VIEWER


class WorkspaceMembershipUpdate(SchemaBase):
    role: WorkspaceRole | None = None
    status: WorkspaceMembershipStatus | None = None


class WorkspaceMembershipRead(SchemaBase):
    id: UUID
    workspace_id: UUID
    user_id: UUID
    role: WorkspaceRole
    status: WorkspaceMembershipStatus
    created_at: datetime
    updated_at: datetime
