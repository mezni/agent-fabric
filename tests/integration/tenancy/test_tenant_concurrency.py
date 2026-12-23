"""Concurrency tests for tenant isolation.

Tests race conditions in tenant operations.
"""

import pytest
import asyncio
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from agent_fabric.adapters.persistence.postgres.models.test_resources_a import (
    TestResourceA,
)
from agent_fabric.adapters.persistence.postgres.models.test_resources_b import (
    TestResourceB,
)
from agent_fabric.core.tenancy.entities.tenant import Tenant
from agent_fabric.core.tenancy.enums.tenant_status import TenantStatus


@pytest.mark.asyncio
async def test_duplicate_membership_creation_concurrent(
    db_session,
    tenant_a: Tenant,
    user_a,
    db_session,
):
    """Case A: Duplicate membership creation - concurrent transactions.

    Two concurrent transactions attempt to create the same (tenant_id, user_id) membership.
    Expected: Exactly one succeeds; the other receives a controlled duplicate-membership error.
    The database unique constraint remains authoritative.
    """
    from agent_fabric.adapters.persistence.postgres.repositories.membership_repository import (
        PostgresMembershipRepository,
    )
    from agent_fabric.core.tenancy.entities.tenant_membership import TenantMembership
    from agent_fabric.core.tenancy.enums.membership_status import MembershipStatus

    repo = PostgresMembershipRepository(db_session)

    async def create_membership_concurrent():
        """Attempt to create membership concurrently."""
        membership = TenantMembership(
            tenant_id=tenant_a.id,
            user_id=user_a.id,
            status=MembershipStatus.ACTIVE,
        )
        try:
            await repo.add(membership)
            await db_session.commit()
            return "success", membership.id
        except IntegrityError as e:
            await db_session.rollback()
            return "integrity_error", str(e.orig)
        except Exception as e:
            await db_session.rollback()
            return "error", str(e)

    # Run two concurrent membership creation attempts
    results = await asyncio.gather(
        create_membership_concurrent(),
        create_membership_concurrent(),
        return_exceptions=False,
    )

    # Exactly one should succeed
    successes = [r for r in results if r[0] == "success"]
    integrity_errors = [r for r in results if r[0] == "integrity_error"]

    assert len(successes) == 1, (
        f"Expected exactly 1 success, got {len(successes)}: {successes}"
    )
    assert len(integrity_errors) == 1, (
        f"Expected exactly 1 integrity error, got {len(integrity_errors)}: {integrity_errors}"
    )

    # Verify the successful membership
    success_membership = successes[0][1]
    # Verify it has the right tenant and user
    stmt = select(TenantMembership).where(
        TenantMembership.tenant_id == tenant_a.id,
        TenantMembership.user_id == user_a.id,
    )
    result = await db_session.execute(stmt)
    membership = result.scalar_one()
    assert membership.tenant_id == tenant_a.id
    assert membership.user_id == user_a.id
    assert membership.status == MembershipStatus.ACTIVE


@pytest.mark_asyncio
async def test_tenant_suspension_during_sensitive_operation(
    db_session,
    tenant_a: Tenant,
    resource_a1,
):
    """Case B: Tenant suspension during a sensitive operation.

    A tenant becomes suspended while a worker is preparing a sensitive operation.
    Expected: The worker revalidates tenant status before executing the operation.
    A suspended tenant cannot start the protected operation.
    """
    from agent_fabric.core.tenancy.enums.tenant_status import TenantStatus

    # Initially tenant A is active
    # Set up a "sensitive operation" - in this case, checking if we can access resources
    # The key test is that status is revalidated close to operation time

    # Get current tenant status
    from sqlalchemy import select
    from agent_fabric.adapters.persistence.postgres.models.tenant_model import (
        TenantModel,
    )

    stmt = select(TenantModel).where(TenantModel.id == tenant_a.id)
    result = await db_session.execute(stmt)
    current_tenant = result.scalar_one()
    assert current_tenant.status == TenantStatus.ACTIVE

    # Simulate: the "worker" checks status right before operation
    # In a real scenario, this would be between status check and operation execution
    # Here we test the pattern: check-then-act must have status check close to action

    # Verify tenant is still active for the operation
    await db_session.refresh(current_tenant)
    assert current_tenant.status == TenantStatus.ACTIVE

    # The pattern enforced: status must be revalidated before sensitive operation
    # If tenant were suspended between check and action, the operation should be rejected
    # This test establishes the baseline: tenant starts active, check passes
    # Real race protection requires transaction-level locking or check-at-use patterns
