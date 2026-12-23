"""Shared integration fixtures for tenant isolation tests."""

import os
import uuid
from uuid import UUID

import pytest
from sqlalchemy import inspect
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
)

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


# DATABASE CONFIGURATION
TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+asyncpg://postgres:postgres@localhost/agent_fabric_test",
)


@pytest.fixture(scope="session")
def engine():
    """Create a test database engine (session-scoped)."""
    engine = create_async_engine(TEST_DATABASE_URL, pool_pre_ping=True, echo=False)
    yield engine
    asyncio_get_event_loop = None
    try:
        import asyncio

        asyncio_get_event_loop = asyncio.get_event_loop()
    except ImportError:
        pass
    if asyncio_get_event_loop and not asyncio_get_event_loop.is_closed():
        asyncio_get_event_loop.close()
    asyncio_get_event_loop = None
    try:
        import asyncio

        if asyncio_get_event_loop and not asyncio_get_event_loop.is_closed():
            asyncio_get_event_loop.close()
    except:
        pass
    await engine.dispose()


@pytest.fixture(scope="function", autouse=True)
async def db_session(engine) -> AsyncSession:
    """Create a fresh database session for each test function."""
    async_session_factory = (
        AsyncSession(expire_on_commit=False, autoflush=False)
        .bind(engine)
        .session_factory
    )

    async with async_session_factory() as session:
        # Ensure clean state: remove all tenant-owned data
        from sqlmodel import text

        # Get all tables related to tenancy
        async with engine.begin() as conn:
            # Reflect tables
            await conn.run_sync(lambda metadata: metadata.clear())

        yield session

        # Clean up after test
        await session.rollback()
        await session.close()


# FIXTURES FOR TENANTS AND USERS


@pytest.fixture
async def tenant_a(db_session: AsyncSession) -> Tenant:
    """Tenant A fixture."""
    from agent_fabric.core.tenancy.entities.tenant import Tenant
    from agent_fabric.adapters.persistence.postgres.repositories.tenant_repository import (
        PostgresTenantRepository,
    )

    repo = PostgresTenantRepository(db_session)
    t = Tenant(name="Tenant A", slug="tenant-a")
    await repo.add(t)
    await db_session.commit()
    # Refresh
    stored = await repo.get_by_id(t.id)
    return stored


@pytest.fixture
async def tenant_b(db_session: AsyncSession) -> Tenant:
    """Tenant B fixture."""
    from agent_fabric.core.tenancy.entities.tenant import Tenant
    from agent_fabric.adapters.persistence.postgres.repositories.tenant_repository import (
        PostgresTenantRepository,
    )

    repo = PostgresTenantRepository(db_session)
    t = Tenant(name="Tenant B", slug="tenant-b")
    await repo.add(t)
    await db_session.commit()
    stored = await repo.get_by_id(t.id)
    return stored


@pytest.fixture
async def user_a(db_session: AsyncSession) -> object:
    """User A fixture - minimal user model."""
    from agent_fabric.adapters.persistence.postgres.repositories.iam_repository import (
        IamUserRepository,
    )

    repo = IamUserRepository(db_session)
    # Create a minimal user - we'll use the model directly
    from agent_fabric.core.identity.entities.user import User
    from agent_fabric.core.identity.enums.user_status import UserStatus

    user = User(
        email=f"userA_{uuid4().hex[:8]}@test.com",
        hashed_password="$argon2id$v=19$m=65536,t=3,p=4$test",
        status=UserStatus.ACTIVE,
    )
    await repo.add(user)
    await db_session.commit()
    stored = await repo.get_by_id(user.id)
    return stored


@pytest.fixture
async def user_b(db_session: AsyncSession) -> object:
    """User B fixture - minimal user model."""
    from agent_fabric.adapters.persistence.postgres.repositories.iam_repository import (
        IamUserRepository,
    )

    repo = IamUserRepository(db_session)
    from agent_fabric.core.identity.entities.user import User
    from agent_fabric.core.identity.enums.user_status import UserStatus

    user = User(
        email=f"userB_{uuid4().hex[:8]}@test.com",
        hashed_password="$argon2id$v=19$m=65536,t=3,p=4$test",
        status=UserStatus.ACTIVE,
    )
    await repo.add(user)
    await db_session.commit()
    stored = await repo.get_by_id(user.id)
    return stored


@pytest.fixture
async def active_membership_a(
    db_session: AsyncSession, tenant_a: Tenant, user_a: object
) -> object:
    """Active membership for User A in Tenant A."""
    from agent_fabric.adapters.persistence.postgres.repositories.membership_repository import (
        PostgresMembershipRepository,
    )

    repo = PostgresMembershipRepository(db_session)
    from agent_fabric.core.tenancy.entities.tenant_membership import TenantMembership
    from agent_fabric.core.tenancy.enums.membership_status import MembershipStatus

    membership = TenantMembership(
        tenant_id=tenant_a.id,
        user_id=user_a.id,
        status=MembershipStatus.ACTIVE,
    )
    await repo.add(membership)
    await db_session.commit()
    stored = await repo.get_by_id(membership.id)
    return stored


@pytest.fixture
async def active_membership_b(
    db_session: AsyncSession, tenant_b: Tenant, user_b: object
) -> object:
    """Active membership for User B in Tenant B."""
    from agent_fabric.adapters.persistence.postgres.repositories.membership_repository import (
        PostgresMembershipRepository,
    )

    repo = PostgresMembershipRepository(db_session)
    from agent_fabric.core.tenancy.entities.tenant_membership import TenantMembership
    from agent_fabric.core.tenancy.enums.membership_status import MembershipStatus

    membership = TenantMembership(
        tenant_id=tenant_b.id,
        user_id=user_b.id,
        status=MembershipStatus.ACTIVE,
    )
    await repo.add(membership)
    await db_session.commit()
    stored = await repo.get_by_id(membership.id)
    return stored


# FIXTURES FOR TENANT CONTEXTS


@pytest.fixture
async def tenant_context_a(
    db_session: AsyncSession, user_a: object, active_membership_a: object
) -> TenantContext:
    """Tenant context for User A in Tenant A."""
    from agent_fabric.application.tenancy.services.tenant_context_service import (
        TenantContextService,
    )
    from agent_fabric.adapters.persistence.postgres.repositories.tenant_repository import (
        PostgresTenantRepository,
    )
    from agent_fabric.adapters.persistence.postgres.repositories.membership_repository import (
        PostgresMembershipRepository,
    )

    repo = PostgresTenantRepository(db_session)
    mrepo = PostgresMembershipRepository(db_session)
    service = TenantContextService(
        tenant_repository=repo,
        membership_repository=mrepo,
        unit_of_work=type("FakeUOW", (), {"commit": lambda: None})(),
    )

    from datetime import datetime, UTC

    context = await service.establish(
        principal=AuthenticatedPrincipal.user(uuid4()),
        tenant_id=tenant_a.id,
    )
    return context


@pytest.fixture
async def tenant_context_b(
    db_session: AsyncSession, user_b: object, active_membership_b: object
) -> TenantContext:
    """Tenant context for User B in Tenant B."""
    from agent_fabric.application.tenancy.services.tenant_context_service import (
        TenantContextService,
    )
    from agent_fabric.adapters.persistence.postgres.repositories.tenant_repository import (
        PostgresTenantRepository,
    )
    from agent_fabric.adapters.persistence.postgres.repositories.membership_repository import (
        PostgresMembershipRepository,
    )

    repo = PostgresTenantRepository(db_session)
    mrepo = PostgresMembershipRepository(db_session)
    service = TenantContextService(
        tenant_repository=repo,
        membership_repository=mrepo,
        unit_of_work=type("FakeUOW", (), {"commit": lambda: None})(),
    )

    from datetime import datetime, UTC

    context = await service.establish(
        principal=AuthenticatedPrincipal.user(uuid4()),
        tenant_id=tenant_b.id,
    )
    return context


# FIXTURES FOR TENANT-OWNED RESOURCES


class Base(DeclarativeBase):
    """Base class for test models."""

    pass


class TestResourceA(Base):
    """Tenant A's resource model."""

    __tablename__ = "test_resources_a"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    tenant_id: Mapped[UUID] = mapped_column(
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    data: Mapped[str] = mapped_column(String(500), nullable=True)


class TestResourceB(Base):
    """Tenant B's resource model."""

    __tablename__ = "test_resources_b"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    tenant_id: Mapped[UUID] = mapped_column(
        ForeignKey("tenants.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    data: Mapped[str] = mapped_column(String(500), nullable=True)


@pytest.fixture
async def resource_a1(db_session: AsyncSession, tenant_a: Tenant) -> TestResourceA:
    """Resource A1 belonging to Tenant A."""
    resource = TestResourceA(
        id=uuid4(),
        tenant_id=tenant_a.id,
        name="Resource A1",
        data="data for tenant A",
    )
    db_session.add(resource)
    await db_session.commit()
    await db_session.refresh(resource)
    return resource


@pytest.fixture
async def resource_a2(db_session: AsyncSession, tenant_a: Tenant) -> TestResourceA:
    """Resource A2 belonging to Tenant A."""
    resource = TestResourceA(
        id=uuid4(),
        tenant_id=tenant_a.id,
        name="Resource A2",
        data="another data for tenant A",
    )
    db_session.add(resource)
    await db_session.commit()
    await db_session.refresh(resource)
    return resource


@pytest.fixture
async def resource_b1(db_session: AsyncSession, tenant_b: Tenant) -> TestResourceB:
    """Resource B1 belonging to Tenant B."""
    resource = TestResourceB(
        id=uuid4(),
        tenant_id=tenant_b.id,
        name="Resource B1",
        data="data for tenant B",
    )
    db_session.add(resource)
    await db_session.commit()
    await db_session.refresh(resource)
    return resource


@pytest.fixture
async def resource_b2(db_session: AsyncSession, tenant_b: Tenant) -> TestResourceB:
    """Resource B2 belonging to Tenant B."""
    resource = TestResourceB(
        id=uuid4(),
        tenant_id=tenant_b.id,
        name="Resource B2",
        data="another data for tenant B",
    )
    db_session.add(resource)
    await db_session.commit()
    await db_session.refresh(resource)
    return resource


# HELPER FUNCTIONS


def assert_resource_belongs_to(resource, expected_tenant_id: UUID):
    """Assert a resource belongs to the expected tenant."""
    assert resource.tenant_id == expected_tenant_id, (
        f"Resource tenant_id {resource.tenant_id} != expected {expected_tenant_id}"
    )


def assert_principal_is_user(principal):
    """Assert principal is a user type."""
    assert principal.principal_type == PrincipalType.USER
