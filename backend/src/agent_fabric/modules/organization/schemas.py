"""Pydantic schemas for the organizational domain."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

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


def _reject_explicit_none(value: object) -> object:
    """Reject explicit nulls for optional update fields backed by NOT NULL columns."""
    if value is None:
        raise ValueError("Value cannot be null; omit the field to leave it unchanged.")
    return value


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

    @field_validator("name", "slug", "status", mode="before")
    @classmethod
    def _no_nulls(cls, value: object) -> object:
        return _reject_explicit_none(value)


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

    @field_validator("name", "status", mode="before")
    @classmethod
    def _no_nulls(cls, value: object) -> object:
        return _reject_explicit_none(value)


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

    @field_validator("name", "slug", "status", mode="before")
    @classmethod
    def _no_nulls(cls, value: object) -> object:
        return _reject_explicit_none(value)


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

    @field_validator("email", "display_name", "status", mode="before")
    @classmethod
    def _no_nulls(cls, value: object) -> object:
        return _reject_explicit_none(value)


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

    @field_validator("role", "status", mode="before")
    @classmethod
    def _no_nulls(cls, value: object) -> object:
        return _reject_explicit_none(value)


class WorkspaceMembershipRead(SchemaBase):
    id: UUID
    workspace_id: UUID
    user_id: UUID
    role: WorkspaceRole
    status: WorkspaceMembershipStatus
    created_at: datetime
    updated_at: datetime
