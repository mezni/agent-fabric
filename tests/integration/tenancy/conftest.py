"""Shared integration fixtures for tenant isolation tests."""

import os
import uuid
from uuid import UUID

import pytest
from sqlalchemy import inspect
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from agent_fabric.adapters.persistence.postgres.models.tenant_model import TenantModel
from agent_fabric.adapters.persistence.postgres.models.tenant_membership_model import (
    TenantMembershipModel,
)
from agent_fabric.adapters.persistence.postgres.models.user_model import UserModel
from agent_fabric.core.tenancy.entities.tenant import Tenant
from agent_fabric.core.tenancy.enums.tenant_status import TenantStatus
from agent_fabric.core.tenancy.enums.membership_status import MembershipStatus
from agent_fabric.core.tenancy.exceptions import (
    MembershipNotFoundError,
    TenantNotFoundError,
)
from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
    PrincipalType,
)

TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+asyncpg://postgres:postgres@localhost/agent_fabric_test",
)


@pytest.fixture(scope="session")
def engine():
    """Create a test database engine (session-scoped)."""
    import asyncio

    async def _create_engine():
        _engine = create_async_engine(TEST_DATABASE_URL, pool_pre_ping=True, echo=False)
        return _engine

    loop = asyncio.get_event_loop()
    engine = loop.run_until_complete(_create_engine())

    yield engine

    loop.run_until_complete(engine.dispose())


@pytest.fixture(scope="function", autouse=True)
async def db_session(engine) -> AsyncSession:
    """Create a fresh database session for each test function."""
    async_session_factory = AsyncSession(
        expire_on_commit=False, autoflush=False, bind=engine
    )

    async with async_session_factory() as session:
        yield session
        await session.rollback()
