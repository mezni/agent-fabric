import os

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from agent_fabric.infrastructure.database.base import Base
from agent_fabric.modules.organization import models as organization_models  # noqa: F401


@pytest.fixture(scope="session")
def postgres_engine():
    """Session-scoped PostgreSQL engine for integration tests.

    Uses TEST_DATABASE_URL when configured. If not configured, yields None so
    integration tests can decide how to behave (skip or fall back).
    """
    database_url = os.getenv("TEST_DATABASE_URL")

    if not database_url:
        yield None
        return

    if not database_url.startswith("postgresql+psycopg://"):
        raise RuntimeError("TEST_DATABASE_URL must use the postgresql+psycopg driver.")

    engine = create_engine(
        database_url,
        pool_pre_ping=True,
    )

    with engine.connect() as connection:
        connection.exec_driver_sql("SELECT 1")

    yield engine

    engine.dispose()


@pytest.fixture
def postgres_session(postgres_engine):
    if postgres_engine is None:
        pytest.skip("TEST_DATABASE_URL is not configured.")

    Base.metadata.drop_all(postgres_engine)
    Base.metadata.create_all(postgres_engine)

    with Session(postgres_engine, expire_on_commit=False) as session:
        yield session
        session.rollback()

    Base.metadata.drop_all(postgres_engine)
