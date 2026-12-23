from uuid import UUID

from sqlalchemy import select

from agent_fabric.adapters.persistence.postgres.base import Base
from agent_fabric.adapters.persistence.postgres.models import TenantModel
from agent_fabric.core.tenancy.entities.tenant import Tenant
from agent_fabric.core.tenancy.enums.tenant_status import TenantStatus
from agent_fabric.core.tenancy.exceptions import (
    TenantAlreadyExistsError,
    TenantNotFoundError,
)


class PostgresTenantRepository:
    """
    PostgreSQL implementation of the Tenant repository.

    This class belongs to the infrastructure layer. Application services
    should depend on the repository port, not this implementation.
    """

    def __init__(self, session) -> None:
        self.session = session

    async def get_by_id(self, tenant_id: UUID) -> Tenant | None:
        """Query by tenant UUID."""
        statement = select(TenantModel).where(TenantModel.id == tenant_id)
        result = await self.session.scalars(statement)
        orm_tenant = result.one_or_none()
        if orm_tenant is None:
            return None
        return self._to_domain(orm_tenant)

    async def get_by_slug(self, slug: str) -> Tenant | None:
        """Query by normalized slug."""
        statement = select(TenantModel).where(TenantModel.slug == slug.lower())
        result = await self.session.scalars(statement)
        orm_tenant = result.one_or_none()
        if orm_tenant is None:
            return None
        return self._to_domain(orm_tenant)

    async def add(self, tenant: Tenant) -> None:
        """Convert domain tenant to ORM model and add."""
        # Check for duplicate slug before adding
        existing = await self.get_by_slug(tenant.slug)
        if existing is not None:
            raise TenantAlreadyExistsError(
                f"A tenant with slug '{tenant.slug}' already exists."
            )

        orm_tenant = self._to_orm(tenant)
        self.session.add(orm_tenant)

    async def update(self, tenant: Tenant) -> None:
        """Load existing model and update fields."""
        existing = await self.get_by_id(tenant.id)
        if existing is None:
            raise TenantNotFoundError(f"Tenant with id '{tenant.id}' not found.")

        # Update fields from domain model
        existing.name = tenant.name
        existing.slug = tenant.slug.lower()
        existing.status = tenant.status.value
        existing.updated_at = (
            datetime.now(tenant.updated_at.tzinfo)
            if tenant.updated_at.tzinfo
            else datetime.now()
        )

    async def list(
        self,
        *,
        offset: int = 0,
        limit: int = 100,
    ) -> list[Tenant]:
        """Query ordered by creation date, with pagination."""
        if offset < 0:
            raise ValueError("offset cannot be negative")

        if not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500")

        statement = (
            select(TenantModel)
            .order_by(TenantModel.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.scalars(statement)
        return [self._to_domain(t) for t in result.all()]

    def _to_domain(self, orm_tenant: TenantModel) -> Tenant:
        """Map ORM record to domain entity explicitly."""
        from datetime import UTC, datetime

        return Tenant(
            id=orm_tenant.id,
            name=orm_tenant.name,
            slug=orm_tenant.slug,
            status=TenantStatus(orm_tenant.status),
            created_at=orm_tenant.created_at,
            updated_at=orm_tenant.updated_at,
        )

    def _to_orm(self, tenant: Tenant) -> TenantModel:
        """Map domain entity to ORM record explicitly."""
        from datetime import datetime, timezone

        return TenantModel(
            id=tenant.id,
            name=tenant.name,
            slug=tenant.slug,
            status=tenant.status.value,
            created_at=tenant.created_at,
            updated_at=tenant.updated_at,
        )
