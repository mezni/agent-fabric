import pytest
from sqlalchemy.exc import IntegrityError

from agent_fabric.modules.organization.models import (
    Client,
    Environment,
    EnvironmentType,
    Workspace,
)


pytestmark = pytest.mark.integration


def test_workspace_cannot_reference_another_clients_environment(
    postgres_session,
):
    client_a = Client(name="Client A", slug="client-a")
    client_b = Client(name="Client B", slug="client-b")

    postgres_session.add_all([client_a, client_b])
    postgres_session.flush()

    environment_b = Environment(
        client_id=client_b.id,
        name="Development",
        type=EnvironmentType.DEV.value,
    )
    postgres_session.add(environment_b)
    postgres_session.flush()

    invalid_workspace = Workspace(
        client_id=client_a.id,
        environment_id=environment_b.id,
        name="Invalid workspace",
        slug="invalid-workspace",
    )

    postgres_session.add(invalid_workspace)

    with pytest.raises(IntegrityError):
        postgres_session.flush()

    postgres_session.rollback()


def test_workspace_rejects_duplicate_slug_in_same_environment(
    postgres_session,
):
    client = Client(name="Client A", slug="client-a")
    postgres_session.add(client)
    postgres_session.flush()

    environment = Environment(
        client_id=client.id,
        name="Development",
        type=EnvironmentType.DEV.value,
    )
    postgres_session.add(environment)
    postgres_session.flush()

    first = Workspace(
        client_id=client.id,
        environment_id=environment.id,
        name="Architecture",
        slug="architecture",
    )
    postgres_session.add(first)
    postgres_session.flush()

    duplicate = Workspace(
        client_id=client.id,
        environment_id=environment.id,
        name="Architecture duplicate",
        slug="architecture",
    )
    postgres_session.add(duplicate)

    with pytest.raises(IntegrityError):
        postgres_session.flush()

    postgres_session.rollback()


def test_client_cannot_have_two_environments_of_same_type(
    postgres_session,
):
    client = Client(name="Client A", slug="client-a")
    postgres_session.add(client)
    postgres_session.flush()

    postgres_session.add(
        Environment(
            client_id=client.id,
            name="Development",
            type=EnvironmentType.DEV.value,
        )
    )
    postgres_session.flush()

    postgres_session.add(
        Environment(
            client_id=client.id,
            name="Dev Environment",
            type=EnvironmentType.DEV.value,
        )
    )

    with pytest.raises(IntegrityError):
        postgres_session.flush()

    postgres_session.rollback()
