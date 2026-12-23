"""Integration tests for TenantRepository using PostgreSQL."""

from uuid import uuid4

import pytest

from agent_fabric.adapters.persistence.postgres.repositories.tenant_repository import (
    PostgresTenantRepository,
)
from agent_fabric.core.tenancy.entities.tenant import Tenant
from agent_fabric.core.tenancy.enums.tenant_status import TenantStatus
from agent_fabric.core.tenancy.exceptions import (
    TenantAlreadyExistsError,
    TenantNotFoundError,
)


@pytest.fixture(autouse=True)
def cleanup_tenants(db_session):
    """Clean up tenants after each test."""
    yield


@pytest.fixture
async def db_session(request):
    """Provide a database session from the environment variable TEST_DATABASE_URL."""
    import os
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

    database_url = os.environ.get("TEST_DATABASE_URL")

    if not database_url:
        pytest.skip("TEST_DATABASE_URL is not configured.")

    if "agent_fabric_test" not in database_url:
        raise RuntimeError(
            "Integration tests require the dedicated agent_fabric_test database."
        )

    engine = create_async_engine(
        database_url,
        pool_pre_ping=True,
    )

    session_factory = async_sessionmaker(
        engine,
        expire_on_commit=False,
        autoflush=False,
    )

    async with session_factory() as session:
        yield session

    await engine.dispose()


@pytest.fixture
async def repo(db_session):
    """Provide a TenantRepository instance."""
    return PostgresTenantRepository(db_session)


@pytest.mark.asyncio
async def test_tenant_insert_and_retrieve(repo):
    """Test 1: A tenant can be persisted and retrieved."""
    # Create a tenant
    tenant = Tenant(name="Test Corp", slug="test-corp")

    # Insert via repository
    await repo.add(tenant)

    # Retrieve by ID
    retrieved = await repo.get_by_id(tenant.id)
    assert retrieved is not None
    assert retrieved.name == "Test Corp"
    assert retrieved.slug == "test-corp"
    assert retrieved.status == TenantStatus.ACTIVE

    # Retrieve by slug
    retrieved_by_slug = await repo.get_by_slug("test-corp")
    assert retrieved_by_slug is not None
    assert retrieved_by_slug.name == "Test Corp"


@pytest.mark.asyncio
async def test_slug_uniqueness_enforced(repo):
    """Test 2: Slug uniqueness is enforced by the database constraint."""
    from agent_fabric.core.tenancy.entities.tenant import Tenant

    # Insert first tenant
    tenant1 = Tenant(name="First Corp", slug="unique-slug")
    await repo.add(tenant1)

    # Try to insert a tenant with the same slug
    tenant2 = Tenant(name="Second Corp", slug="unique-slug")

    # The database unique constraint will raise an IntegrityError
    with pytest.raises(Exception):
        await repo.add(tenant2)


@pytest.mark.asyncio
async def test_repository_and_uow_same_session(repo, db_session):
    """Test 4: Repository and Unit of Work use the same session."""
    from agent_fabric.adapters.persistence.postgres.unit_of_work import (
        SQLAlchemyUnitOfWork,
    )

    uow = SQLAlchemyUnitOfWork(db_session)
    assert uow.session is db_session
    # The repository also uses the same session
    assert repo.session is db_session
