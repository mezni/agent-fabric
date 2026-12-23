from agent_fabric.core.tenancy.exceptions import InvalidMembershipTransitionError
from uuid import uuid4

import pytest

from agent_fabric.core.tenancy import (
    MembershipStatus,
    TenantMembership,
)


def create_membership():
    return TenantMembership(
        tenant_id=uuid4(),
        user_id=uuid4(),
    )


def test_create_membership():
    membership = create_membership()

    assert membership.status == MembershipStatus.ACTIVE
    assert membership.is_active


def test_suspend_membership():
    membership = create_membership()
    membership.suspend()

    assert membership.status == MembershipStatus.SUSPENDED
    assert not membership.is_active


def test_revoke_membership():
    membership = create_membership()
    membership.revoke()

    assert membership.status == MembershipStatus.REVOKED
    assert not membership.is_active


def test_revoked_membership_cannot_be_reactivated():
    membership = create_membership()
    membership.revoke()

    with pytest.raises(InvalidMembershipTransitionError):
        membership.activate()


def test_revoked_membership_cannot_be_suspended():
    membership = create_membership()
    membership.revoke()

    with pytest.raises(InvalidMembershipTransitionError):
        membership.suspend()
