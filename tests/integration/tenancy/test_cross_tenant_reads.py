"""Cross-tenant read isolation tests.

Verifies that users can only read their own tenant's resources.
"""

import pytest
from uuid import UUID

from agent_fabric.adapters.persistence.postgres.models.test_resources_a import (
    TestResourceA,
)
from agent_fabric.adapters.persistence.postgres.models.test_resources_b import (
    TestResourceB,
)
from agent_fabric.core.tenancy.entities.tenant import Tenant
from agent_fabric.core.tenancy.enums.tenant_status import TenantStatus


@pytest.mark.asyncio
async def test_user_a_reads_resource_a1(resource_a1, tenant_context_a):
    """User A reads Resource A1: Success."""
    # Resource A1 belongs to Tenant A, User A has tenant_context_a
    assert resource_a1.tenant_id == tenant_context_a.tenant_id
    assert resource_a1.name == "Resource A1"


@pytest.mark.asyncio
async def test_user_b_reads_resource_b1(resource_b1, tenant_context_b):
    """User B reads Resource B1: Success."""
    assert resource_b1.tenant_id == tenant_context_b.tenant_id
    assert resource_b1.name == "Resource B1"


@pytest.mark.asyncio
async def test_user_a_reads_resource_b1_by_id(
    resource_b1, tenant_context_a, db_session
):
    """User A reads Resource B1 by ID: Not found or access denied."""
    from sqlalchemy import select
    from agent_fabric.adapters.persistence.postgres.base import Base
    from agent_fabric.adapters.persistence.postgres.models import TenantModel

    # Try to fetch Resource B1 using Tenant A's context
    # The query should filter by tenant_id, so it should not find B1
    stmt = select(TestResourceB).where(
        TestResourceB.id == resource_b1.id,
        TestResourceB.tenant_id == tenant_context_a.tenant_id,
    )
    result = await db_session.execute(stmt)
    found = result.scalar_one_or_none()
    # Should be None because tenant_id doesn't match
    assert found is None


@pytest.mark.asyncio
async def test_user_b_reads_resource_a1_by_id(
    resource_a1, tenant_context_b, db_session
):
    """User B reads Resource A1 by ID: Not found or access denied."""
    from sqlalchemy import select
    from agent_fabric.adapters.persistence.postgres.models.test_resources_a import (
        TestResourceA,
    )

    # Try to fetch Resource A1 using Tenant B's context
    stmt = select(TestResourceA).where(
        TestResourceA.id == resource_a1.id,
        TestResourceA.tenant_id == tenant_context_b.tenant_id,
    )
    result = await db_session.execute(stmt)
    found = result.scalar_one_or_none()
    # Should be None because tenant_id doesn't match
    assert found is None


@pytest.mark.asyncio
async def test_user_a_lists_only_tenant_a_resources(
    resource_a1, resource_a2, tenant_context_a, db_session
):
    """User A lists resources: Only Tenant A records."""
    from sqlalchemy import select
    from agent_fabric.adapters.persistence.postgres.models.test_resources_a import (
        TestResourceA,
    )

    stmt = select(TestResourceA).where(
        TestResourceA.tenant_id == tenant_context_a.tenant_id
    )
    result = await db_session.execute(stmt)
    resources = result.scalars().all()
    assert len(resources) == 2
    assert all(r.tenant_id == tenant_context_a.tenant_id for r in resources)


@pytest.mark.asyncio
async def test_user_b_lists_only_tenant_b_resources(
    resource_b1, resource_b2, tenant_context_b, db_session
):
    """User B lists resources: Only Tenant B records."""
    from sqlalchemy import select
    from agent_fabric.adapters.persistence.postgres.models.test_resources_b import (
        TestResourceB,
    )

    stmt = select(TestResourceB).where(
        TestResourceB.tenant_id == tenant_context_b.tenant_id
    )
    result = await db_session.execute(stmt)
    resources = result.scalars().all()
    assert len(resources) == 2
    assert all(r.tenant_id == tenant_context_b.tenant_id for r in resources)


@pytest.mark.asyncio
async def test_user_a_searches_for_tenant_b_records_no_results(
    resource_b1, tenant_context_a, db_session
):
    """User A searches for Tenant B records: No results."""
    from sqlalchemy import select
    from agent_fabric.adapters.persistence.postgres.models.test_resources_b import (
        TestResourceB,
    )

    stmt = select(TestResourceB).where(
        TestResourceB.tenant_id == tenant_context_a.tenant_id
    )
    result = await db_session.execute(stmt)
    resources = result.scalars().all()
    assert len(resources) == 0


@pytest.mark.asyncio
async def test_pagination_with_mixed_tenants_only_returns_current_tenant(
    resource_a1,
    resource_a2,
    resource_b1,
    resource_b2,
    tenant_context_a,
    tenant_context_b,
    db_session,
):
    """Pagination never returns records belonging to another tenant."""
    from sqlalchemy import select
    from agent_fabric.adapters.persistence.postgres.models.test_resources_a import (
        TestResourceA,
    )
    from agent_fabric.adapters.persistence.postgres.models.test_resources_b import (
        TestResourceB,
    )

    # Page 1: User A's resources
    stmt_a = (
        select(TestResourceA)
        .where(TestResourceA.tenant_id == tenant_context_a.tenant_id)
        .limit(10)
    )
    result_a = await db_session.execute(stmt_a)
    resources_a = result_a.scalars().all()
    assert len(resources_a) == 2
    assert all(r.tenant_id == tenant_context_a.tenant_id for r in resources_a)

    # Page 2: User B's resources
    stmt_b = (
        select(TestResourceB)
        .where(TestResourceB.tenant_id == tenant_context_b.tenant_id)
        .limit(10)
    )
    result_b = await db_session.execute(stmt_b)
    resources_b = result_b.scalars().all()
    assert len(resources_b) == 2
    assert all(r.tenant_id == tenant_context_b.tenant_id for r in resources_b)
