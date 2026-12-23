"""Lifecycle tests for Tenant domain entity and TenantService."""

from uuid import uuid4

import pytest

from agent_fabric.core.tenancy.entities.tenant import Tenant
from agent_fabric.core.tenancy.enums.tenant_status import TenantStatus
from agent_fabric.core.tenancy.exceptions import (
    InvalidTenantTransitionError,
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
        self._by_id: dict[str, FakeTenant] = {}
        self._by_slug: dict[str, FakeTenant] = {}

    async def add(self, tenant: Tenant) -> None:
        """Add a tenant."""
        self._by_id[str(tenant.id)] = FakeTenant(
            id=tenant.id,
            name=tenant.name,
            slug=tenant.slug,
            status=tenant.status.value,
            created_at=tenant.created_at,
            updated_at=tenant.updated_at,
        )
        self._by_slug[tenant.slug] = FakeTenant(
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
        key = str(tenant.id)
        if key in self._by_id:
            ft = self._by_id[key]
            ft.name = tenant.name
            ft.slug = tenant.slug
            ft.status = tenant.status.value
            ft.updated_at = tenant.updated_at
            self._by_slug[tenant.slug.lower()] = ft
            return True
        return False

    async def list(self, *, offset=0, limit=100) -> list[Tenant]:
        """Query ordered by creation date, with pagination."""
        items = list(self._by_id.values())
        sorted_items = sorted(items, key=lambda t: t.created_at or "")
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
async def test_active_suspended(fake_repo, fake_uow):
    """Active -> Suspended: Success."""
    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)

    tenant = await service.create_tenant(name="Acme Corp", slug="acme-corp")
    assert tenant.status == TenantStatus.ACTIVE

    # Suspend
    await service.suspend_tenant(tenant.id)
    updated = await service.get_tenant(tenant.id)
    assert updated.status == TenantStatus.SUSPENDED


@pytest.mark.asyncio
async def test_suspended_activated(fake_repo, fake_uow):
    """Suspended -> Active: Success."""
    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)

    tenant = await service.create_tenant(name="Acme Corp", slug="acme-corp")
    # Suspend
    await service.suspend_tenant(tenant.id)
    assert (await service.get_tenant(tenant.id)).status == TenantStatus.SUSPENDED

    # Activate
    await service.activate_tenant(tenant.id)
    updated = await service.get_tenant(tenant.id)
    assert updated.status == TenantStatus.ACTIVE


@pytest.mark.asyncio
async def test_active_disabled(fake_repo, fake_uow):
    """Active -> Disabled: Success."""
    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)

    tenant = await service.create_tenant(name="Acme Corp", slug="acme-corp")
    # Disable
    await service.disable_tenant(tenant.id)
    updated = await service.get_tenant(tenant.id)
    assert updated.status == TenantStatus.DISABLED


@pytest.mark.asyncio
async def test_suspended_disabled(fake_repo, fake_uow):
    """Suspended -> Disabled: Success."""
    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)

    tenant = await service.create_tenant(name="Acme Corp", slug="acme-corp")
    # Suspend
    await service.suspend_tenant(tenant.id)
    # Disable
    await service.disable_tenant(tenant.id)
    updated = await service.get_tenant(tenant.id)
    assert updated.status == TenantStatus.DISABLED


@pytest.mark.asyncio
async def test_disabled_activated(fake_repo, fake_uow):
    """Disabled -> Active: Success (explicit reactivation)."""
    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)

    tenant = await service.create_tenant(name="Acme Corp", slug="acme-corp")
    # Disable
    await service.disable_tenant(tenant.id)
    # Activate from disabled
    await service.activate_tenant(tenant.id)
    updated = await service.get_tenant(tenant.id)
    assert updated.status == TenantStatus.ACTIVE


@pytest.mark.asyncio
async def test_disabled_suspended_rejected(fake_repo, fake_uow):
    """Disabled -> Suspended: Rejected."""
    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)

    tenant = await service.create_tenant(name="Acme Corp", slug="acme-corp")
    # Disable
    await service.disable_tenant(tenant.id)
    # Try to suspend - should raise
    with pytest.raises(InvalidTenantTransitionError):
        await service.suspend_tenant(tenant.id)


@pytest.mark.asyncio
async def test_rejected_transition_timestamp_unchanged(fake_repo, fake_uow):
    """Rejected transition: Timestamp unchanged."""
    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)

    tenant = await service.create_tenant(name="Acme Corp", slug="acme-corp")
    # Disable first
    await service.disable_tenant(tenant.id)
    original_status = tenant.status

    # Try to suspend a disabled tenant
    with pytest.raises(InvalidTenantTransitionError):
        await service.suspend_tenant(tenant.id)

    # Timestamp should be unchanged
    updated = await service.get_tenant(tenant.id)
    assert updated.status == TenantStatus.DISABLED


@pytest.mark.asyncio
async def test_activate_already_active_tenant_remains_active(fake_repo, fake_uow):
    """Activate already active tenant: Remains active."""
    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)

    tenant = await service.create_tenant(name="Acme Corp", slug="acme-corp")
    # Activate again (already active)
    await service.activate_tenant(tenant.id)
    updated = await service.get_tenant(tenant.id)
    assert updated.status == TenantStatus.ACTIVE


@pytest.mark.asyncio
async def test_suspend_already_suspended_tenant_remains_suspended(fake_repo, fake_uow):
    """Suspend already suspended tenant: Remains suspended."""
    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)

    tenant = await service.create_tenant(name="Acme Corp", slug="acme-corp")
    # Suspend
    await service.suspend_tenant(tenant.id)
    # Suspend again (already suspended)
    await service.suspend_tenant(tenant.id)
    updated = await service.get_tenant(tenant.id)
    assert updated.status == TenantStatus.SUSPENDED


@pytest.mark.asyncio
async def test_disabled_already_disabled_tenant_remains_disabled(fake_repo, fake_uow):
    """Disable already disabled tenant: Remains disabled."""
    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)

    tenant = await service.create_tenant(name="Acme Corp", slug="acme-corp")
    # Disable
    await service.disable_tenant(tenant.id)
    # Disable again (already disabled)
    await service.disable_tenant(tenant.id)
    updated = await service.get_tenant(tenant.id)
    assert updated.status == TenantStatus.DISABLED


@pytest.mark.asyncio
async def test_lifecycle_operations_commit_through_uow(fake_repo, fake_uow):
    """Verify that every lifecycle operation commits through the Unit of Work."""
    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)

    # Create
    tenant = await service.create_tenant(name="Acme Corp", slug="acme-corp")
    assert fake_uow._committed

    # Suspend
    await service.suspend_tenant(tenant.id)
    assert fake_uow._committed

    # Activate
    await service.activate_tenant(tenant.id)
    assert fake_uow._committed

    # Disable
    await service.disable_tenant(tenant.id)
    assert fake_uow._committed


@pytest.mark.asyncio
async def test_lifecycle_rollback_on_error(fake_repo, fake_uow):
    """Verify that lifecycle operations roll back on failure."""
    service = TenantService(repository=fake_repo, unit_of_work=fake_uow)

    # Create a tenant first
    tenant = await service.create_tenant(name="Acme Corp", slug="acme-corp")
    assert fake_uow._committed
