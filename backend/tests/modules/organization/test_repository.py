import uuid

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from agent_fabric.infrastructure.database.base import Base
from agent_fabric.modules.organization.models import (
    Client,
    Environment,
    EnvironmentType,
    Workspace,
)
from agent_fabric.modules.organization.repository import OrganizationRepository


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

    with Session(engine) as db_session:
        yield db_session

    engine.dispose()


@pytest.fixture
def organization_data(session):
    client_a = Client(name="Client A", slug="client-a")
    client_b = Client(name="Client B", slug="client-b")

    session.add_all([client_a, client_b])
    session.flush()

    environment_a = Environment(
        client_id=client_a.id,
        name="Development",
        type=EnvironmentType.DEV.value,
    )
    environment_b = Environment(
        client_id=client_b.id,
        name="Development",
        type=EnvironmentType.DEV.value,
    )

    session.add_all([environment_a, environment_b])
    session.flush()

    workspace_a = Workspace(
        client_id=client_a.id,
        environment_id=environment_a.id,
        name="Architecture",
        slug="architecture",
    )
    workspace_b = Workspace(
        client_id=client_b.id,
        environment_id=environment_b.id,
        name="Architecture",
        slug="architecture",
    )

    session.add_all([workspace_a, workspace_b])
    session.flush()

    return {
        "client_a": client_a,
        "client_b": client_b,
        "environment_a": environment_a,
        "environment_b": environment_b,
        "workspace_a": workspace_a,
        "workspace_b": workspace_b,
    }


def test_get_workspace_is_scoped_to_client(session, organization_data):
    repository = OrganizationRepository(session)
    data = organization_data

    result = repository.get_workspace(
        data["client_a"].id,
        data["workspace_b"].id,
    )

    assert result is None


def test_list_workspaces_returns_only_client_workspaces(
    session,
    organization_data,
):
    repository = OrganizationRepository(session)
    data = organization_data

    results = repository.list_workspaces(data["client_a"].id)

    assert len(results) == 1
    assert results[0].id == data["workspace_a"].id


def test_get_environment_is_scoped_to_client(session, organization_data):
    repository = OrganizationRepository(session)
    data = organization_data

    result = repository.get_environment(
        data["client_a"].id,
        data["environment_b"].id,
    )

    assert result is None


def test_get_workspace_returns_none_for_unknown_id(session):
    repository = OrganizationRepository(session)

    result = repository.get_workspace(
        uuid.uuid4(),
        uuid.uuid4(),
    )

    assert result is None


def test_repository_does_not_commit(session):
    repository = OrganizationRepository(session)
    client = Client(name="Client C", slug="client-c")

    repository.add_client(client)

    assert session.in_transaction()
    assert session.get(Client, client.id) is not None
