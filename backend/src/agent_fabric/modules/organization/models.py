"""SQLAlchemy models for Agent Fabric's organizational domain."""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import StrEnum

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    String,
    UniqueConstraint,
    column,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid

from agent_fabric.infrastructure.database.base import Base


class EnvironmentType(StrEnum):
    DEV = "DEV"
    TEST = "TEST"
    PROD = "PROD"


class ClientStatus(StrEnum):
    ACTIVE = "ACTIVE"
    SUSPENDED = "SUSPENDED"


class EnvironmentStatus(StrEnum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"


class WorkspaceStatus(StrEnum):
    ACTIVE = "ACTIVE"
    ARCHIVED = "ARCHIVED"


class UserStatus(StrEnum):
    ACTIVE = "ACTIVE"
    DISABLED = "DISABLED"


class WorkspaceRole(StrEnum):
    OWNER = "OWNER"
    ADMIN = "ADMIN"
    ARCHITECT = "ARCHITECT"
    DEVELOPER = "DEVELOPER"
    VIEWER = "VIEWER"


class Client(Base):
    """A customer tenant and the top-level isolation boundary."""

    __tablename__ = "clients"

    __table_args__ = (
        UniqueConstraint("slug", name="uq_clients_slug"),
        CheckConstraint(
            "length(trim(name)) > 0",
            name="ck_clients_name_not_empty",
        ),
        CheckConstraint(
            "length(trim(slug)) > 0",
            name="ck_clients_slug_not_empty",
        ),
        CheckConstraint(
            "status IN ('ACTIVE', 'SUSPENDED')",
            name="ck_clients_status",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=ClientStatus.ACTIVE.value,
        server_default=ClientStatus.ACTIVE.value,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    environments: Mapped[list[Environment]] = relationship(
        back_populates="client",
        foreign_keys="Environment.client_id",
    )
    workspaces: Mapped[list[Workspace]] = relationship(
        back_populates="client",
        foreign_keys="Workspace.client_id",
    )


class Environment(Base):
    """An execution environment belonging to exactly one client."""

    __tablename__ = "environments"

    __table_args__ = (
        UniqueConstraint(
            "client_id",
            "name",
            name="uq_environments_client_name",
        ),
        UniqueConstraint(
            "client_id",
            "type",
            name="uq_environments_client_type",
        ),
        # Required as the target of Workspace's composite foreign key.
        UniqueConstraint(
            "client_id",
            "id",
            name="uq_environments_client_id",
        ),
        CheckConstraint(
            "type IN ('DEV', 'TEST', 'PROD')",
            name="ck_environments_type",
        ),
        CheckConstraint(
            "status IN ('ACTIVE', 'INACTIVE')",
            name="ck_environments_status",
        ),
        CheckConstraint(
            "length(trim(name)) > 0",
            name="ck_environments_name_not_empty",
        ),
        Index("ix_environments_client_id", "client_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    client_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("clients.id", ondelete="RESTRICT"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    type: Mapped[str] = mapped_column(String(20), nullable=False)
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=EnvironmentStatus.ACTIVE.value,
        server_default=EnvironmentStatus.ACTIVE.value,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    client: Mapped[Client] = relationship(
        back_populates="environments",
        foreign_keys=[client_id],
    )
    workspaces: Mapped[list[Workspace]] = relationship(
        back_populates="environment",
        foreign_keys="Workspace.environment_id",
        primaryjoin="Environment.id == Workspace.environment_id",
        viewonly=True,
    )


class Workspace(Base):
    """A workspace scoped to one client and one of its environments."""

    __tablename__ = "workspaces"

    __table_args__ = (
        ForeignKeyConstraint(
            ["client_id", "environment_id"],
            ["environments.client_id", "environments.id"],
            name="fk_workspaces_client_environment",
            ondelete="RESTRICT",
        ),
        UniqueConstraint(
            "environment_id",
            "slug",
            name="uq_workspaces_environment_slug",
        ),
        CheckConstraint(
            "length(trim(name)) > 0",
            name="ck_workspaces_name_not_empty",
        ),
        CheckConstraint(
            "length(trim(slug)) > 0",
            name="ck_workspaces_slug_not_empty",
        ),
        CheckConstraint(
            "status IN ('ACTIVE', 'ARCHIVED')",
            name="ck_workspaces_status",
        ),
        Index("ix_workspaces_client_id", "client_id"),
        Index("ix_workspaces_environment_id", "environment_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    client_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("clients.id", ondelete="RESTRICT"),
        nullable=False,
    )
    environment_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=WorkspaceStatus.ACTIVE.value,
        server_default=WorkspaceStatus.ACTIVE.value,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    client: Mapped[Client] = relationship(
        back_populates="workspaces",
        foreign_keys=[client_id],
    )
    environment: Mapped[Environment] = relationship(
        back_populates="workspaces",
        foreign_keys=[environment_id],
        primaryjoin=(
            "and_(Workspace.environment_id == Environment.id, "
            "Workspace.client_id == Environment.client_id)"
        ),
        overlaps="workspaces",
    )
    memberships: Mapped[list[WorkspaceMembership]] = relationship(
        back_populates="workspace",
        foreign_keys="WorkspaceMembership.workspace_id",
    )


class User(Base):
    """A platform user; membership determines workspace access."""

    __tablename__ = "users"

    __table_args__ = (
        UniqueConstraint("email", name="uq_users_email"),
        Index(
            "uq_users_email_lower",
            func.lower(column("email")),
            unique=True,
        ),
        CheckConstraint(
            "length(trim(email)) > 0",
            name="ck_users_email_not_empty",
        ),
        CheckConstraint(
            "length(trim(display_name)) > 0",
            name="ck_users_display_name_not_empty",
        ),
        CheckConstraint(
            "status IN ('ACTIVE', 'DISABLED')",
            name="ck_users_status",
        ),
        Index("ix_users_status", "status"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    email: Mapped[str] = mapped_column(String(320), nullable=False)
    display_name: Mapped[str] = mapped_column(String(200), nullable=False)
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=UserStatus.ACTIVE.value,
        server_default=UserStatus.ACTIVE.value,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    memberships: Mapped[list[WorkspaceMembership]] = relationship(
        back_populates="user",
        foreign_keys="WorkspaceMembership.user_id",
    )


class WorkspaceMembershipStatus(StrEnum):
    ACTIVE = "ACTIVE"
    SUSPENDED = "SUSPENDED"


class WorkspaceMembership(Base):
    """Associates a user with a workspace and an assigned role."""

    __tablename__ = "workspace_memberships"

    __table_args__ = (
        UniqueConstraint(
            "workspace_id",
            "user_id",
            name="uq_workspace_memberships_workspace_user",
        ),
        CheckConstraint(
            "role IN ('OWNER', 'ADMIN', 'ARCHITECT', 'DEVELOPER', 'VIEWER')",
            name="ck_workspace_memberships_role",
        ),
        CheckConstraint(
            "status IN ('ACTIVE', 'SUSPENDED')",
            name="ck_workspace_memberships_status",
        ),
        Index("ix_workspace_memberships_user_id", "user_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    workspace_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("workspaces.id", ondelete="RESTRICT"),
        nullable=False,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    role: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default=WorkspaceRole.VIEWER.value,
        server_default=WorkspaceRole.VIEWER.value,
    )
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=WorkspaceMembershipStatus.ACTIVE.value,
        server_default=WorkspaceMembershipStatus.ACTIVE.value,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    workspace: Mapped[Workspace] = relationship(
        back_populates="memberships",
        foreign_keys=[workspace_id],
    )
    user: Mapped[User] = relationship(
        back_populates="memberships",
        foreign_keys=[user_id],
    )
