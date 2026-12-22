"""Tests for the organizational model: Client, Environment, Workspace, User, WorkspaceMembership.

These tests verify SQLAlchemy model behavior and PostgreSQL integrity constraints.
Each test is self-contained with its own data to ensure isolation.
"""

import os
import uuid

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import configure_mappers

from agent_fabric.modules.organization.models import (
    Client,
    Environment,
    User,
    Workspace,
    WorkspaceMembership,
)

pytestmark = pytest.mark.integration


@pytest.fixture(scope="function")
def db_session(postgres_engine):
    """Provide an isolated PostgreSQL session per test.

    Prefers the shared postgres_engine (TEST_DATABASE_URL). Falls back to the
    app-configured DATABASE_URL when TEST_DATABASE_URL is not set, so existing
    local workflows keep working.
    """
    from sqlalchemy.orm import Session

    from agent_fabric.infrastructure.database.base import Base
    from agent_fabric.infrastructure.database.session import get_engine, get_session_factory

    if postgres_engine is not None:
        Base.metadata.drop_all(postgres_engine)
        Base.metadata.create_all(postgres_engine)
        with Session(postgres_engine, expire_on_commit=False) as session:
            yield session
            session.rollback()
        Base.metadata.drop_all(postgres_engine)
        return

    # Fallback: use DATABASE_URL (legacy/local). Skip if not configured.
    if not os.getenv("DATABASE_URL"):
        pytest.skip("TEST_DATABASE_URL or DATABASE_URL must be configured for integration tests.")

    engine = get_engine()
    Base.metadata.create_all(bind=engine)
    session = get_session_factory()()
    try:
        yield session
    finally:
        session.rollback()
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def fresh_client(db_session):
    c = Client(
        id=uuid.uuid4(),
        name="Test Client",
        slug=f"test-client-{uuid.uuid4().hex[:8]}",
        status="ACTIVE",
    )
    db_session.add(c)
    db_session.commit()
    db_session.refresh(c)
    return c


@pytest.fixture
def fresh_environments(fresh_client, db_session):
    envs = {}
    for env_type in ["DEV", "TEST", "PROD"]:
        env = Environment(
            client_id=fresh_client.id,
            name=f"env-{env_type.lower()}-{uuid.uuid4().hex[:6]}",
            type=env_type,
            status="ACTIVE",
        )
        db_session.add(env)
        db_session.commit()
        db_session.refresh(env)
        envs[env_type] = env
    return envs


@pytest.fixture
def fresh_workspace(fresh_client, fresh_environments, db_session):
    ws = Workspace(
        id=uuid.uuid4(),
        client_id=fresh_client.id,
        environment_id=fresh_environments["DEV"].id,
        name="Test Workspace",
        slug=f"test-workspace-{uuid.uuid4().hex[:8]}",
        status="ACTIVE",
    )
    db_session.add(ws)
    db_session.commit()
    db_session.refresh(ws)
    return ws


@pytest.fixture
def fresh_user(db_session):
    u = User(
        id=uuid.uuid4(),
        email=f"test-{uuid.uuid4().hex[:8]}@example.com",
        display_name="Test User",
        status="ACTIVE",
    )
    db_session.add(u)
    db_session.commit()
    db_session.refresh(u)
    return u


def test_models_configure_without_overlap_warnings():
    # Should configure cleanly (no overlap warnings). Also smoke-check table names.
    configure_mappers()
    assert Client.__tablename__ == "clients"
    assert Environment.__tablename__ == "environments"
    assert Workspace.__tablename__ == "workspaces"
    assert User.__tablename__ == "users"
    assert WorkspaceMembership.__tablename__ == "workspace_memberships"


def test_workspace_has_composite_client_environment_foreign_key():
    constraints = Workspace.__table__.foreign_key_constraints
    composite = [c for c in constraints if c.name == "fk_workspaces_client_environment"]
    assert len(composite) == 1
    constraint = composite[0]
    assert [c.name for c in constraint.columns] == ["client_id", "environment_id"]
    assert [e.target_fullname for e in constraint.elements] == [
        "environments.client_id",
        "environments.id",
    ]


class TestClient:
    def test_create_client(self, fresh_client):
        assert fresh_client.id is not None
        assert fresh_client.status == "ACTIVE"

    def test_client_slug_uniqueness(self, db_session):
        slug = f"unique-{uuid.uuid4().hex[:8]}"
        db_session.add(Client(id=uuid.uuid4(), name="One", slug=slug, status="ACTIVE"))
        db_session.commit()
        db_session.add(Client(id=uuid.uuid4(), name="Two", slug=slug, status="ACTIVE"))
        with pytest.raises(IntegrityError):
            db_session.commit()
        db_session.rollback()


class TestEnvironment:
    def test_create_environments_and_uniqueness(self, fresh_client, fresh_environments, db_session):
        assert len(fresh_environments) == 3
        assert {e.type for e in fresh_environments.values()} == {"DEV", "TEST", "PROD"}

        db_session.add(
            Environment(
                client_id=fresh_client.id,
                name=fresh_environments["DEV"].name,
                type="TEST",
                status="ACTIVE",
            )
        )
        with pytest.raises(IntegrityError):
            db_session.commit()
        db_session.rollback()

        db_session.add(
            Environment(
                client_id=fresh_client.id,
                name=f"env-new-{uuid.uuid4().hex[:6]}",
                type="DEV",
                status="ACTIVE",
            )
        )
        with pytest.raises(IntegrityError):
            db_session.commit()
        db_session.rollback()


class TestWorkspace:
    def test_create_workspace(self, fresh_workspace, fresh_client, fresh_environments):
        assert fresh_workspace.client_id == fresh_client.id
        assert fresh_workspace.environment_id == fresh_environments["DEV"].id

    def test_workspace_slug_unique_per_environment(
        self, fresh_client, fresh_environments, fresh_workspace, db_session
    ):
        # Same slug in a different environment is allowed.
        ws_other_env = Workspace(
            id=uuid.uuid4(),
            client_id=fresh_client.id,
            environment_id=fresh_environments["TEST"].id,
            name="Other Env Workspace",
            slug=fresh_workspace.slug,
            status="ACTIVE",
        )
        db_session.add(ws_other_env)
        db_session.commit()

        # Same slug in the same environment is rejected.
        dup = Workspace(
            id=uuid.uuid4(),
            client_id=fresh_client.id,
            environment_id=fresh_environments["DEV"].id,
            name="Dup",
            slug=fresh_workspace.slug,
            status="ACTIVE",
        )
        db_session.add(dup)
        with pytest.raises(IntegrityError):
            db_session.commit()
        db_session.rollback()

    def test_workspace_cannot_reference_other_client_environment(self, fresh_client, db_session):
        other_client = Client(
            id=uuid.uuid4(),
            name="Other Client",
            slug=f"other-client-{uuid.uuid4().hex[:8]}",
            status="ACTIVE",
        )
        db_session.add(other_client)
        db_session.commit()
        db_session.refresh(other_client)

        other_env = Environment(
            id=uuid.uuid4(),
            client_id=other_client.id,
            name=f"other-env-{uuid.uuid4().hex[:6]}",
            type="DEV",
            status="ACTIVE",
        )
        db_session.add(other_env)
        db_session.commit()
        db_session.refresh(other_env)

        bad_workspace = Workspace(
            id=uuid.uuid4(),
            client_id=fresh_client.id,
            environment_id=other_env.id,
            name="Invalid Workspace",
            slug=f"invalid-{uuid.uuid4().hex[:8]}",
            status="ACTIVE",
        )
        db_session.add(bad_workspace)
        with pytest.raises(IntegrityError):
            db_session.commit()
        db_session.rollback()


class TestUser:
    def test_create_user(self, fresh_user):
        assert fresh_user.status == "ACTIVE"

    def test_user_email_uniqueness(self, fresh_user, db_session):
        db_session.add(
            User(
                id=uuid.uuid4(),
                email=fresh_user.email,
                display_name="Other",
                status="ACTIVE",
            )
        )
        with pytest.raises(IntegrityError):
            db_session.commit()
        db_session.rollback()


class TestWorkspaceMembership:
    def test_create_membership(self, fresh_workspace, fresh_user, db_session):
        mem = WorkspaceMembership(
            id=uuid.uuid4(),
            workspace_id=fresh_workspace.id,
            user_id=fresh_user.id,
            role="DEVELOPER",
            status="ACTIVE",
        )
        db_session.add(mem)
        db_session.commit()
        db_session.refresh(mem)
        assert mem.status == "ACTIVE"

    def test_membership_unique_workspace_user(self, fresh_workspace, fresh_user, db_session):
        db_session.add(
            WorkspaceMembership(
                id=uuid.uuid4(),
                workspace_id=fresh_workspace.id,
                user_id=fresh_user.id,
                role="DEVELOPER",
                status="ACTIVE",
            )
        )
        db_session.commit()

        db_session.add(
            WorkspaceMembership(
                id=uuid.uuid4(),
                workspace_id=fresh_workspace.id,
                user_id=fresh_user.id,
                role="VIEWER",
                status="ACTIVE",
            )
        )
        with pytest.raises(IntegrityError):
            db_session.commit()
        db_session.rollback()

    def test_membership_allows_same_user_in_other_workspace_and_other_user_in_same_workspace(
        self, fresh_client, fresh_environments, fresh_workspace, fresh_user, db_session
    ):
        other_user = User(
            id=uuid.uuid4(),
            email=f"other-{uuid.uuid4().hex[:8]}@example.com",
            display_name="Other User",
            status="ACTIVE",
        )
        db_session.add(other_user)
        db_session.commit()
        db_session.refresh(other_user)

        db_session.add(
            WorkspaceMembership(
                id=uuid.uuid4(),
                workspace_id=fresh_workspace.id,
                user_id=other_user.id,
                role="VIEWER",
                status="ACTIVE",
            )
        )
        db_session.commit()

        second_workspace = Workspace(
            id=uuid.uuid4(),
            client_id=fresh_client.id,
            environment_id=fresh_environments["TEST"].id,
            name="Second Workspace",
            slug=f"second-{uuid.uuid4().hex[:8]}",
            status="ACTIVE",
        )
        db_session.add(second_workspace)
        db_session.commit()
        db_session.refresh(second_workspace)

        db_session.add(
            WorkspaceMembership(
                id=uuid.uuid4(),
                workspace_id=second_workspace.id,
                user_id=fresh_user.id,
                role="OWNER",
                status="ACTIVE",
            )
        )
        db_session.commit()
