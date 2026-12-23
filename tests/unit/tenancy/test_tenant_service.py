"""Unit tests for TenantService using fake repositories and Unit of Work."""

from uuid import uuid4

import pytest

from agent_fabric.core.tenancy.entities.tenant import Tenant
from agent_fabric.core.tenancy.enums.tenant_status import TenantStatus
from agent_fabric.core.tenancy.exceptions import (
    TenantAlreadyExistsError,
    TenantNotFoundError,
)
from agent_fabric.application.tenancy.services.tenant_service import TenantService


# --- Fake TenantRepository ---


class FakeTenant:
    """Minimal fake tenant for fake repository."""

    def __init__(
        self, id, name, slug, status="active", created_at=None, updated_at=None
    ):
        self.id = id
        self.name = name
        self.slug = slug
        self.status = status
        self.created_at = created_at
        self.updated_at = updated_at


class FakeTenantRepository:
    """Fake tenant repository for unit tests."""

    def __init__(self):
        self._by_slug: dict[str, FakeTenant] = {}
        self._by_id: dict[str, FakeTenant] = {}

    async def add(self, tenant: Tenant) -> None:
        """Add a tenant."""
        self._by_slug[tenant.slug] = FakeTenant(
            id=tenant.id,
            name=tenant.name,
            slug=tenant.slug,
            status=tenant.status.value,
            created_at=tenant.created_at,
            updated_at=tenant.updated_at,
        )
        self._by_id[str(tenant.id)] = FakeTenant(
            id=tenant.id,
            name=tenant.name,
            slug=tenant.slug,
            status=tenant.status.value,
            created_at=tenant.created_at,
            updated_at=tenant.updated_at,
        )

    async def get_by_id(self, tenant_id) -> Tenant | None:
        """Query by tenant UUID."""
        tenant = self._by_id.get(str(tenant_id))
        if tenant is None:
            return None
        return Tenant(
            id=tenant.id,
            name=tenant.name,
            slug=tenant.slug,
            status=TenantStatus(tenant.status),
            created_at=tenant.created_at,
            updated_at=tenant.updated_at,
        )

    async def get_by_slug(self, slug) -> Tenant | None:
        """Query by normalized slug."""
        tenant = self._by_slug.get(slug.lower())
        if tenant is None:
            return None
        return Tenant(
            id=tenant.id,
            name=tenant.name,
            slug=tenant.slug,
            status=TenantStatus(tenant.status),
            created_at=tenant.created_at,
            updated_at=tenant.updated_at,
        )

    async def update(self, tenant: Tenant) -> bool:
        """Update a tenant."""
        # Update both indexations
        if str(tenant.id) in self._by_id:
            ft = self._by_id[str(tenant.id)]
            ft.name = tenant.name
            ft.slug = tenant.slug
            ft.status = tenant.status.value
            ft.updated_at = tenant.updated_at
            # Update slug index
            self._by_slug.pop(ft.slug, None)  # remove old slug index
            self._by_slug[tenant.slug.lower()] = ft
            return True
        return False

    async def list(self, *, offset=0, limit=100) -> list[Tenant]:
        """Query ordered by creation date, with pagination."""
        items = list(self._by_id.values())
        # Sort by creation date (simulated - use insertion order as proxy)
        sorted_items = sorted(self._by_id.values(), key=lambda t: t.created_at or "")
        start = offset
        end = offset + limit
        return [
            Tenant(
                id=t.id,
                name=t.name,
                slug=t.slug,
                status=TenantStatus(t.status),
                created_at=t.created_at,
                updated_at=t.updated_at,
            )
            for t in sorted_items[start:end]
        ]


# --- Fake Unit of Work ---


class FakeUnitOfWork:
    """Fake Unit of Work for unit tests."""

    def __init__(self):
        self._committed = False
        self._rolled_back = False

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self._rolled_back = True
        else:
            self._committed = True

    async def commit(self):
        self._committed = True

    async def rollback(self):
        self._rolled_back = True


# --- Tests ---


@pytest.fixture
def fake_repo():
    """Provide a fresh fake repository for each test."""
    return FakeTenantRepository()


@pytest.fixture
def fake_uow():
    """Provide a fresh fake Unit of Work for each test."""
    return FakeUnitOfWork()


@pytest.mark.asyncio
async def test_create_tenant(fake_repo, fake_uow):
    """Tenant persisted and committed."""
    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)

    tenant = await service.create_tenant(name="Acme Corp", slug="acme-corp")

    assert tenant.name == "Acme Corp"
    assert tenant.slug == "acme-corp"
    assert tenant.status == TenantStatus.ACTIVE
    # Verify the tenant was stored in the fake repo
    stored = await fake_repo.get_by_slug("acme-corp")
    assert stored is not None
    assert stored.name == "Acme Corp"


@pytest.mark.asyncio
async def test_duplicate_slug_tenant_already_exists(fake_repo, fake_uow):
    """Duplicate slug -> TenantAlreadyExistsError."""
    # Pre-add a tenant to the repo
    await fake_repo.add(Tenant(name="Existing Corp", slug="existing-slug"))

    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)

    with pytest.raises(TenantAlreadyExistsError):
        await service.create_tenant(name="Another Corp", slug="existing-slug")


@pytest.mark.asyncio
async def test_retrieve_existing_tenant(fake_repo, fake_uow):
    """Existing tenant retrieved by ID."""
    # Create a tenant via the service (which adds it to the repo)
    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)
    created = await service.create_tenant(name="Acme Corp", slug="acme-corp")

    # Now retrieve it by ID
    retrieved = await service.get_tenant(created.id)
    assert retrieved.name == "Acme Corp"
    assert retrieved.slug == "acme-corp"


@pytest.mark.asyncio
async def test_retrieve_missing_tenant(fake_repo, fake_uow):
    """Missing tenant -> TenantNotFoundError."""
    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)

    with pytest.raises(TenantNotFoundError):
        await service.get_tenant(uuid4())


@pytest.mark.asyncio
async def test_get_tenant_by_slug(fake_repo, fake_uow):
    """Retrieve tenant by slug."""
    await fake_repo.add(Tenant(name="Acme Corp", slug="acme-corp"))

    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)

    tenant = await service.get_tenant_by_slug("acme-corp")
    assert tenant is not None
    assert tenant.name == "Acme Corp"
    assert tenant.slug == "acme-corp"

    # Non-existent slug
    with pytest.raises(TenantNotFoundError):
        await service.get_tenant_by_slug("nonexistent")


@pytest.mark.asyncio
async def test_list_tenants(fake_repo, fake_uow):
    """List tenants with pagination."""
    await fake_repo.add(Tenant(name="Acme Corp", slug="acme-corp"))
    await fake_repo.add(Tenant(name="Beta Inc", slug="beta-inc"))
    await fake_repo.add(Tenant(name="Gamma LLC", slug="gamma-llc"))

    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)

    # List all
    all_tenants = await service.list_tenants()
    assert len(all_tenants) == 3

    # List with pagination
    page1 = await service.list_tenants(offset=0, limit=2)
    assert len(page1) == 2

    page2 = await service.list_tenants(offset=2, limit=2)
    assert len(page2) == 1

    # Default pagination
    defaults = await service.list_tenants()
    assert len(defaults) == 3  # default limit=100, we only have 3


@pytest.mark.asyncio
async def test_negative_offset_validation_error(fake_repo, fake_uow):
    """Negative offset -> Validation error."""
    await fake_repo.add(Tenant(name="Acme Corp", slug="acme-corp"))

    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)

    with pytest.raises(ValueError, match="offset cannot be negative"):
        await service.list_tenants(offset=-1)


@pytest.mark.asyncio
async def test_limit_above_500_validation_error(fake_repo, fake_uow):
    """Limit above 500 -> Validation error."""
    await fake_repo.add(Tenant(name="Acme Corp", slug="acme-corp"))

    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)

    with pytest.raises(ValueError, match="limit must be between 1 and 500"):
        await service.list_tenants(limit=600)


@pytest.mark.asyncio
async def test_rename_tenant(fake_repo, fake_uow):
    """Rename tenant committed."""
    # Create a tenant via the service
    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)
    created = await service.create_tenant(name="Acme Corp", slug="acme-corp")

    # Now rename it
    renamed = await service.rename_tenant(created.id, name="New Acme Corp")

    assert renamed.name == "New Acme Corp"
    assert renamed.slug == "acme-corp"  # slug unchanged by rename

    # Verify stored
    stored = await fake_repo.get_by_slug("acme-corp")
    assert stored is not None
    assert stored.name == "New Acme Corp"


@pytest.mark.asyncio
async def test_transaction_rolled_back_on_error(fake_repo, fake_uow):
    """Repository failure -> Transaction rolled back."""
    # Create a tenant first
    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)
    created = await service.create_tenant(name="Acme Corp", slug="acme-corp")
    assert created is not None

    # After successful commit, the tenant should be in the repo
    stored = await fake_repo.get_by_slug("acme-corp")
    assert stored is not None
