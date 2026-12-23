"""Unit tests for TenantContextService."""

from uuid import uuid4

import pytest

from agent_fabric.core.tenancy.entities.tenant import Tenant
from agent_fabric.core.tenancy.enums.tenant_status import TenantStatus
from agent_fabric.core.tenancy.entities.tenant_membership import TenantMembership
from agent_fabric.core.tenancy.enums.membership_status import MembershipStatus
from agent_fabric.core.tenancy.exceptions import (
    TenantNotFoundError,
    TenantInactiveError,
    MembershipNotFoundError,
    MembershipInactiveError,
    TenantAccessDeniedError,
)
from agent_fabric.core.tenancy.value_objects.tenant_context import TenantContext
from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
    PrincipalType,
)
from agent_fabric.application.tenancy.services.tenant_context_service import (
    TenantContextService,
)


# --- Fake repositories ---


class FakeTenant:
    """Minimal fake tenant for fake repository."""

    def __init__(self, id, name, status="active"):
        self.id = id
        self.name = name
        self.status = status


class FakeMembership:
    """Minimal fake membership for fake repository."""

    def __init__(self, id, tenant_id, user_id, status="active"):
        self.id = id
        self.tenant_id = tenant_id
        self.user_id = user_id
        self.status = status


class FakeTenantRepository:
    """Fake tenant repository for unit tests."""

    def __init__(self):
        self._tenants: dict[str, FakeTenant] = {}

    def add(self, tenant: FakeTenant) -> None:
        self._tenants[str(tenant.id)] = tenant

    async def get_by_id(self, tenant_id) -> FakeTenant | None:
        return self._tenants.get(str(tenant_id))


class FakeMembershipRepository:
    """Fake membership repository for unit tests."""

    def __init__(self):
        self._memberships: dict[str, FakeMembership] = {}

    def add(self, membership: FakeMembership) -> None:
        key = f"{membership.user_id}:{membership.tenant_id}"
        self._memberships[key] = membership

    async def get_by_user_and_tenant(self, user_id, tenant_id) -> FakeMembership | None:
        key = f"{user_id}:{tenant_id}"
        return self._memberships.get(key)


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


# --- Fixtures ---


@pytest.fixture
def fake_tenant_repo():
    """Provide a fresh fake tenant repository for each test."""
    repo = FakeTenantRepository()
    repo.add(FakeTenant(id=uuid4(), name="Acme Corp", status="active"))
    repo.add(FakeTenant(id=uuid4(), name="Suspended Corp", status="suspended"))
    repo.add(FakeTenant(id=uuid4(), name="Disabled Corp", status="disabled"))
    return repo


@pytest.fixture
def fake_membership_repo(fake_tenant_repo):
    """Provide a fresh fake membership repository for each test."""
    repo = FakeMembershipRepository()
    # Find the active tenant ID from the fixture
    active_tenant_id = None
    for t in fake_tenant_repo._tenants.values():
        if t.status == "active":
            active_tenant_id = t.id
            break
    if active_tenant_id:
        # Add an active membership with a known user ID for testing
        test_user_id = uuid4()
        repo.add(
            FakeMembership(
                id=uuid4(),
                tenant_id=active_tenant_id,
                user_id=test_user_id,
                status="active",
            )
        )
    return repo


@pytest.fixture
def fake_uow():
    """Provide a fresh fake Unit of Work for each test."""
    return FakeUnitOfWork()


@pytest.fixture
def service(fake_tenant_repo, fake_membership_repo, fake_uow):
    """Provide a TenantContextService instance for each test."""
    return TenantContextService(
        tenant_repository=fake_tenant_repo,
        membership_repository=fake_membership_repo,
        unit_of_work=fake_uow,
    )


def _create_principal():
    """Helper to create a user principal for tests."""
    return AuthenticatedPrincipal.user(uuid4())


@pytest.mark.asyncio
async def test_active_user_active_tenant_active_membership_context_established(
    service, fake_tenant_repo, fake_membership_repo
):
    """Active user + active tenant + active membership → context established."""
    # Get the active tenant ID
    active_tenant_id = None
    for t in fake_tenant_repo._tenants.values():
        if t.status == "active":
            active_tenant_id = t.id
            break

    if active_tenant_id is None:
        pytest.skip("No active tenant in fixture")

    # Create a user principal
    principal = _create_principal()

    # The fixture already added an active membership for the active tenant
    # with a specific user_id. Add a matching membership for this test.
    # The service looks up by (principal.principal_id, tenant_id), so we need
    # a membership with the principal's user_id.
    matching_membership = FakeMembership(
        id=uuid4(),
        tenant_id=active_tenant_id,
        user_id=principal.principal_id,
        status="active",
    )
    fake_membership_repo.add(matching_membership)

    # Establish context
    context = await service.establish(
        principal=principal,
        tenant_id=active_tenant_id,
    )

    # Verify context
    assert context is not None
    assert context.tenant_id == active_tenant_id
    assert context.principal == principal
    assert context.established_at is not None


@pytest.mark.asyncio
async def test_missing_tenant_rejected(service, fake_tenant_repo, fake_membership_repo):
    """Missing tenant → rejected."""
    # Get an active tenant ID
    active_tenant_id = None
    for t in fake_tenant_repo._tenants.values():
        if t.status == "active":
            active_tenant_id = t.id
            break

    if active_tenant_id is None:
        pytest.skip("No active tenant in fixture")

    # Create a user principal
    principal = _create_principal()

    nonexistent_tenant_id = uuid4()

    with pytest.raises(TenantNotFoundError):
        await service.establish(
            principal=principal,
            tenant_id=nonexistent_tenant_id,
        )


@pytest.mark.asyncio
async def test_suspended_tenant_rejected(
    service, fake_tenant_repo, fake_membership_repo
):
    """Suspended tenant → rejected."""
    # Get suspended tenant ID
    suspended_tenant_id = None
    for t in fake_tenant_repo._tenants.values():
        if t.status == "suspended":
            suspended_tenant_id = t.id
            break

    if suspended_tenant_id is None:
        pytest.skip("No suspended tenant in fixture")

    principal = _create_principal()

    with pytest.raises(TenantInactiveError):
        await service.establish(
            principal=principal,
            tenant_id=suspended_tenant_id,
        )


@pytest.mark.asyncio
async def test_disabled_tenant_rejected(
    service, fake_tenant_repo, fake_membership_repo
):
    """Disabled tenant → rejected."""
    # Get disabled tenant ID
    disabled_tenant_id = None
    for t in fake_tenant_repo._tenants.values():
        if t.status == "disabled":
            disabled_tenant_id = t.id
            break

    if disabled_tenant_id is None:
        pytest.skip("No disabled tenant in fixture")

    principal = _create_principal()

    with pytest.raises(TenantInactiveError):
        await service.establish(
            principal=principal,
            tenant_id=disabled_tenant_id,
        )


@pytest.mark.asyncio
async def test_missing_membership_rejected(
    service, fake_tenant_repo, fake_membership_repo
):
    """Missing membership → rejected."""
    # Get an active tenant
    active_tenant_id = None
    for t in fake_tenant_repo._tenants.values():
        if t.status == "active":
            active_tenant_id = t.id
            break

    if active_tenant_id is None:
        pytest.skip("No active tenant in fixture")

    principal = _create_principal()

    # Use a different user_id that's not in the fixture's membership
    different_user_id = uuid4()

    # Create a principal with the different user_id
    from agent_fabric.core.authentication.entities.authenticated_principal import (
        AuthenticatedPrincipal,
    )

    different_principal = AuthenticatedPrincipal(
        principal_id=different_user_id,
        principal_type=PrincipalType.USER,
    )

    # Try to establish context - should fail because there's no membership for this user/tenant
    with pytest.raises(MembershipNotFoundError):
        await service.establish(
            principal=different_principal,
            tenant_id=active_tenant_id,
        )


@pytest.mark.asyncio
async def test_suspended_membership_rejected(
    service, fake_tenant_repo, fake_membership_repo
):
    """Suspended membership → rejected."""
    # Get an active tenant
    active_tenant_id = None
    for t in fake_tenant_repo._tenants.values():
        if t.status == "active":
            active_tenant_id = t.id
            break

    if active_tenant_id is None:
        pytest.skip("No active tenant in fixture")

    principal = _create_principal()

    # Create a membership with suspended status
    suspended_membership = FakeMembership(
        id=uuid4(),
        tenant_id=active_tenant_id,
        user_id=principal.principal_id,
        status="suspended",
    )
    fake_membership_repo.add(suspended_membership)

    # Try to establish context with suspended membership
    with pytest.raises(MembershipInactiveError):
        await service.establish(
            principal=principal,
            tenant_id=active_tenant_id,
        )


@pytest.mark.asyncio
async def test_revoked_membership_rejected(
    service, fake_tenant_repo, fake_membership_repo
):
    """Revoked membership → rejected."""
    # Get an active tenant
    active_tenant_id = None
    for t in fake_tenant_repo._tenants.values():
        if t.status == "active":
            active_tenant_id = t.id
            break

    if active_tenant_id is None:
        pytest.skip("No active tenant in fixture")

    principal = _create_principal()

    # Create a membership with revoked status
    revoked_membership = FakeMembership(
        id=uuid4(),
        tenant_id=active_tenant_id,
        user_id=principal.principal_id,
        status="revoked",
    )
    fake_membership_repo.add(revoked_membership)

    # Try to establish context with revoked membership
    with pytest.raises(MembershipInactiveError):
        await service.establish(
            principal=principal,
            tenant_id=active_tenant_id,
        )


@pytest.mark.asyncio
async def test_service_identity_rejected(
    service, fake_tenant_repo, fake_membership_repo
):
    """Service identity → rejected."""
    from agent_fabric.core.authentication.entities.authenticated_principal import (
        AuthenticatedPrincipal,
    )
    from agent_fabric.core.authentication.enums import PrincipalType

    # Create a service principal using the factory method
    principal = AuthenticatedPrincipal.service_identity(uuid4())

    # Get an active tenant
    active_tenant_id = None
    for t in fake_tenant_repo._tenants.values():
        if t.status == "active":
            active_tenant_id = t.id
            break

    if active_tenant_id is None:
        pytest.skip("No active tenant in fixture")

    # Try to establish context with service identity
    with pytest.raises(TenantAccessDeniedError):
        await service.establish(
            principal=principal,
            tenant_id=active_tenant_id,
        )


@pytest.mark.asyncio
async def test_context_contains_principal_and_tenant_id(
    service, fake_tenant_repo, fake_membership_repo
):
    """Context contains the exact principal and tenant ID."""
    # Get an active tenant
    active_tenant_id = None
    for t in fake_tenant_repo._tenants.values():
        if t.status == "active":
            active_tenant_id = t.id
            break

    if active_tenant_id is None:
        pytest.skip("No active tenant in fixture")

    principal = _create_principal()

    # Also add an active membership with the same user ID
    active_membership = FakeMembership(
        id=uuid4(),
        tenant_id=active_tenant_id,
        user_id=principal.principal_id,
        status="active",
    )
    fake_membership_repo.add(active_membership)

    # Establish context
    context = await service.establish(
        principal=principal,
        tenant_id=active_tenant_id,
    )

    # Verify context contains exact values
    assert context.tenant_id == active_tenant_id
    assert context.principal == principal
    # Verify established_at is timezone-aware
    assert context.established_at.tzinfo is not None


@pytest.mark.asyncio
async def test_invalid_principal_type_rejected(
    service, fake_tenant_repo, fake_membership_repo
):
    """Wrong principal type → rejected (TenantAccessDeniedError)."""
    # Create a service principal using the factory method
    principal = AuthenticatedPrincipal.service_identity(uuid4())

    # Get an active tenant
    active_tenant_id = None
    for t in fake_tenant_repo._tenants.values():
        if t.status == "active":
            active_tenant_id = t.id
            break

    if active_tenant_id is None:
        pytest.skip("No active tenant in fixture")

    # Try to establish context with service identity
    with pytest.raises(TenantAccessDeniedError):
        await service.establish(
            principal=principal,
            tenant_id=active_tenant_id,
        )
