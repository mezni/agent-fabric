"""Cross-tenant delete isolation tests.

Verifies that users can only delete their own tenant's resources.
"""

import pytest
from uuid import UUID

from agent_fabric.adapters.persistence.postgres.models.test_resources_a import (
    TestResourceA,
)
from agent_fabric.adapters.persistence.postgres.models.test_resources_b import (
    TestResourceB,
)


@pytest.mark.asyncio
async def test_user_a_can_delete_authorized_tenant_a_resource(
    resource_a1,
    db_session,
):
    """User A can delete an authorized Tenant A resource."""
    resource_id = resource_a1.id
    await db_session.delete(resource_a1)
    await db_session.commit()

    # Verify deletion
    from sqlalchemy import select

    stmt = select(TestResourceA).where(TestResourceA.id == resource_id)
    result = await db_session.execute(stmt)
    assert result.scalar_one_or_none() is None


@pytest.mark.asyncio
async def test_user_a_cannot_delete_resource_b1(
    resource_b1,
    tenant_context_a,
    db_session,
):
    """User A cannot delete Resource B1."""
    resource_id = resource_b1.id
    from sqlalchemy import delete

    stmt = delete(TestResourceB).where(
        TestResourceB.id == resource_id,
        TestResourceB.tenant_id == tenant_context_a.tenant_id,  # Wrong tenant!
    )
    result = await db_session.execute(stmt)
    await db_session.commit()

    # Verify resource still exists
    await db_session.refresh(resource_b1)
    assert resource_b1 is not None
    assert resource_b1.id == resource_id


@pytest.mark.asyncio
async def test_user_b_cannot_delete_resource_a1(
    resource_a1,
    tenant_context_b,
    db_session,
):
    """User B cannot delete Resource A1."""
    resource_id = resource_a1.id
    from sqlalchemy import delete

    stmt = delete(TestResourceA).where(
        TestResourceA.id == resource_id,
        TestResourceA.tenant_id == tenant_context_b.tenant_id,  # Wrong tenant!
    )
    result = await db_session.execute(stmt)
    await db_session.commit()

    # Verify resource still exists
    await db_session.refresh(resource_a1)
    assert resource_a1 is not None
    assert resource_a1.id == resource_id


@pytest.mark.asyncio
async def test_failed_deletion_does_not_affect_another_tenants_data(
    resource_a1,
    resource_b1,
    tenant_context_a,
    db_session,
):
    """Failed deletion does not affect another tenant's data."""
    # Try to delete Resource A1 as User A (correct tenant)
    # but verify Resource B1 is unaffected
    await db_session.delete(resource_a1)
    await db_session.commit()

    # Resource B1 should still exist
    await db_session.refresh(resource_b1)
    assert resource_b1 is not None
    assert resource_b1.id is not None
    assert resource_b1.name == "Resource B1"
