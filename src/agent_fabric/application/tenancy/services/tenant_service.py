from agent_fabric.core.tenancy.entities.tenant import Tenant
from agent_fabric.core.tenancy.exceptions import (
    TenantAlreadyExistsError,
    TenantNotFoundError,
    InvalidTenantTransitionError,
)
from agent_fabric.core.tenancy.enums.tenant_status import TenantStatus


class TenantService:
    """
    Application service for tenant management.

    Uses Unit of Work pattern for transaction boundaries.
    Does not import adapters or FastAPI - depends only on ports.
    """

    def __init__(self, repository, unit_of_work) -> None:
        self._repository = repository
        self._unit_of_work = unit_of_work

    async def create_tenant(self, *, name: str, slug: str) -> Tenant:
        """
        Create a new tenant.

        Business rules:
        1. Normalize the slug consistently.
        2. Check whether the slug already exists.
        3. Raise TenantAlreadyExistsError if it does.
        4. Construct the domain Tenant.
        5. Persist through the repository.
        6. Commit through the Unit of Work.
        """
        # Normalize slug (the repository's add method also checks, but we check here first)
        normalized_slug = slug.strip().lower()

        # Check for duplicate slug at the application level
        existing = await self._repository.get_by_slug(normalized_slug)
        if existing is not None:
            raise TenantAlreadyExistsError(
                f"A tenant with slug '{normalized_slug}' already exists."
            )

        # Construct the domain Tenant
        tenant = Tenant(name=name, slug=normalized_slug)

        # Persist through the repository
        await self._repository.add(tenant)

        # Commit through the Unit of Work
        async with self._unit_of_work:
            await self._unit_of_work.commit()

        return tenant

    async def get_tenant(self, tenant_id) -> Tenant:
        """
        Retrieve a tenant by ID.

        Returns the domain tenant.
        Raises TenantNotFoundError if missing.
        """
        tenant = await self._repository.get_by_id(tenant_id)
        if tenant is None:
            raise TenantNotFoundError(f"Tenant with id '{tenant_id}' not found.")
        return tenant

    async def get_tenant_by_slug(self, slug: str) -> Tenant:
        """
        Retrieve a tenant by slug.

        Returns the domain tenant.
        """
        tenant = await self._repository.get_by_slug(slug)
        if tenant is None:
            raise TenantNotFoundError(f"Tenant with slug '{slug}' not found.")
        return tenant

    async def list_tenants(self, *, offset: int = 0, limit: int = 100) -> list[Tenant]:
        """
        List tenants with bounded pagination.

        Enforced rules:
        - Default: offset 0, limit 100
        - Maximum: 500
        - Reject negative offsets and invalid limits
        """
        if offset < 0:
            raise ValueError("offset cannot be negative")

        if not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500")

        return await self._repository.list(offset=offset, limit=limit)

    async def activate_tenant(self, tenant_id) -> Tenant:
        """
        Activate a tenant.

        Rules:
        1. Retrieve the tenant.
        2. Raise TenantNotFoundError if missing.
        3. Execute the domain Tenant.activate() method.
        4. Persist the change.
        5. Commit through the Unit of Work.
        """
        # 1. Retrieve the tenant
        tenant = await self.get_tenant(tenant_id)

        # 2. Execute the domain method (allowed from any status)
        tenant.activate()

        # 2. Persist the change
        await self._repository.update(tenant)

        # 3. Commit through the Unit of Work
        async with self._unit_of_work:
            await self._unit_of_work.commit()

        return tenant

    async def suspend_tenant(self, tenant_id) -> Tenant:
        """Suspend a tenant.

        Rules:
        1. Retrieve the tenant.
        2. Raise TenantNotFoundError if missing.
        3. Execute the domain Tenant.suspend() method (raises InvalidTenantTransitionError
           if tenant is DISABLED).
        4. Persist the change.
        5. Commit through the existing Unit of Work.
        """
        # 1. Retrieve the tenant
        tenant = await self.get_tenant(tenant_id)

        # 2. Execute the domain suspend method
        tenant.suspend()

        # 3. Persist the change
        await self._repository.update(tenant)

        # 4. Commit through the Unit of Work
        async with self._unit_of_work:
            await self._unit_of_work.commit()

        return tenant

    async def disable_tenant(self, tenant_id) -> Tenant:
        """Disable a tenant.

        Rules:
        1. Retrieve the tenant.
        2. Raise TenantNotFoundError if missing.
        3. Execute the domain Tenant.disable() method.
        4. Persist the change.
        5. Commit through the existing Unit of Work.
        """
        # 1. Retrieve the tenant
        tenant = await self.get_tenant(tenant_id)

        # 2. Execute the domain disable method
        tenant.disable()

        # 2. Persist the change
        await self._repository.update(tenant)

        # 3. Commit through the Unit of Work
        async with self._unit_of_work:
            await self._unit_of_work.commit()

        return tenant
