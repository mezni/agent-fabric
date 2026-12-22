import uuid

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from agent_fabric.infrastructure.database.base import Base
from agent_fabric.modules.organization.exceptions import (
    InactiveUserError,
    LastWorkspaceOwnerError,
    ResourceNotFoundError,
)
from agent_fabric.modules.organization.models import (
    Client,
    Environment,
    EnvironmentType,
    User,
    UserStatus,
    Workspace,
    WorkspaceMembership,
    WorkspaceRole,
)
from agent_fabric.modules.organization.schemas import WorkspaceCreate
from agent_fabric.modules.organization.service import (
    ActorContext,
    OrganizationService,
)


@pytest.fixture
def session():
    engine = create_engine(
        "sqlite+pysqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)

    with Session(engine, expire_on_commit=False) as db_session:
        yield db_session

    engine.dispose()


@pytest.fixture
def organization(session):
    client = Client(name="Acme", slug="acme")
    session.add(client)
    session.flush()

    environment = Environment(
        client_id=client.id,
        name="Development",
        type=EnvironmentType.DEV.value,
    )
    user = User(
        email="owner@example.com",
        display_name="Workspace Owner",
        status=UserStatus.ACTIVE.value,
    )
    session.add_all([environment, user])
    session.commit()

    return {
        "client": client,
        "environment": environment,
        "user": user,
    }


def test_create_workspace_creates_initial_owner(session, organization):
    service = OrganizationService(session)
    data = organization

    workspace = service.create_workspace(
        data["client"].id,
        data["environment"].id,
        WorkspaceCreate(name="Architecture", slug="architecture"),
        initial_owner_id=data["user"].id,
    )

    membership = service.repository.get_membership_by_user(
        workspace.id,
        data["user"].id,
    )

    assert workspace.client_id == data["client"].id
    assert membership is not None
    assert membership.role == WorkspaceRole.OWNER.value


def test_create_workspace_rejects_environment_from_another_client(
    session,
    organization,
):
    service = OrganizationService(session)

    other_client = Client(name="Other", slug="other")
    session.add(other_client)
    session.flush()

    other_environment = Environment(
        client_id=other_client.id,
        name="Development",
        type=EnvironmentType.DEV.value,
    )
    session.add(other_environment)
    session.commit()

    with pytest.raises(ResourceNotFoundError):
        service.create_workspace(
            organization["client"].id,
            other_environment.id,
            WorkspaceCreate(name="Invalid", slug="invalid"),
            initial_owner_id=organization["user"].id,
        )


def test_create_workspace_rejects_inactive_initial_owner(
    session,
    organization,
):
    inactive_user = User(
        email="inactive@example.com",
        display_name="Inactive User",
        status=UserStatus.DISABLED.value,
    )
    session.add(inactive_user)
    session.commit()

    service = OrganizationService(session)

    with pytest.raises(InactiveUserError):
        service.create_workspace(
            organization["client"].id,
            organization["environment"].id,
            WorkspaceCreate(name="Architecture", slug="architecture"),
            initial_owner_id=inactive_user.id,
        )

    assert (
        service.repository.get_workspace_by_slug(
            organization["client"].id,
            organization["environment"].id,
            "architecture",
        )
        is None
    )


def test_last_workspace_owner_cannot_remove_themselves(
    session,
    organization,
):
    service = OrganizationService(session)
    data = organization

    workspace = Workspace(
        client_id=data["client"].id,
        environment_id=data["environment"].id,
        name="Architecture",
        slug="architecture",
    )
    session.add(workspace)
    session.flush()

    membership = WorkspaceMembership(
        workspace_id=workspace.id,
        user_id=data["user"].id,
        role=WorkspaceRole.OWNER.value,
    )
    session.add(membership)
    session.commit()

    with pytest.raises(LastWorkspaceOwnerError):
        service.remove_membership(
            data["client"].id,
            workspace.id,
            membership.id,
            actor=ActorContext(user_id=data["user"].id),
        )

    assert (
        service.repository.get_membership(
            workspace.id,
            membership.id,
        )
        is not None
    )
