from datetime import UTC, datetime
from uuid import uuid4

import pytest

from agent_fabric.core.authorization import (
    Role,
    RoleAssignment,
    RoleScopeType,
)


def create_platform_role() -> Role:
    return Role(
        name="Platform Administrator",
        scope_type=RoleScopeType.PLATFORM,
    )


def create_tenant_role() -> Role:
    return Role(
        name="Tenant Administrator",
        scope_type=RoleScopeType.TENANT,
    )


def test_assign_role_to_user() -> None:
    role = create_tenant_role()
    user_id = uuid4()
    tenant_id = uuid4()

    assignment = RoleAssignment.create(
        role=role,
        user_id=user_id,
        scope_id=tenant_id,
    )

    assert assignment.role_id == role.id
    assert assignment.user_id == user_id
    assert assignment.service_identity_id is None
    assert assignment.scope_type == RoleScopeType.TENANT
    assert assignment.scope_id == tenant_id


def test_assign_role_to_service_identity() -> None:
    role = create_platform_role()
    service_identity_id = uuid4()

    assignment = RoleAssignment.create(
        role=role,
        service_identity_id=service_identity_id,
    )

    assert assignment.service_identity_id == service_identity_id
    assert assignment.user_id is None
    assert assignment.scope_type == RoleScopeType.PLATFORM
    assert assignment.scope_id is None


def test_assignment_rejects_both_principal_types() -> None:
    with pytest.raises(ValueError):
        RoleAssignment(
            role_id=uuid4(),
            scope_type=RoleScopeType.PLATFORM,
            user_id=uuid4(),
            service_identity_id=uuid4(),
        )


def test_assignment_rejects_missing_principal() -> None:
    with pytest.raises(ValueError):
        RoleAssignment(
            role_id=uuid4(),
            scope_type=RoleScopeType.PLATFORM,
        )


def test_platform_assignment_rejects_scope_id() -> None:
    with pytest.raises(ValueError):
        RoleAssignment(
            role_id=uuid4(),
            scope_type=RoleScopeType.PLATFORM,
            user_id=uuid4(),
            scope_id=uuid4(),
        )


def test_tenant_assignment_requires_scope_id() -> None:
    with pytest.raises(ValueError):
        RoleAssignment(
            role_id=uuid4(),
            scope_type=RoleScopeType.TENANT,
            user_id=uuid4(),
        )


def test_assignment_validates_matching_role() -> None:
    role = create_tenant_role()

    assignment = RoleAssignment.create(
        role=role,
        user_id=uuid4(),
        scope_id=uuid4(),
    )

    assignment.validate_role_scope(role)


def test_assignment_rejects_different_role() -> None:
    role = create_tenant_role()
    another_role = create_tenant_role()

    assignment = RoleAssignment.create(
        role=role,
        user_id=uuid4(),
        scope_id=uuid4(),
    )

    with pytest.raises(ValueError, match="different role"):
        assignment.validate_role_scope(another_role)


def test_assignment_rejects_scope_mismatch() -> None:
    role = create_tenant_role()

    assignment = RoleAssignment(
        role_id=role.id,
        scope_type=RoleScopeType.PLATFORM,
        user_id=uuid4(),
    )

    with pytest.raises(ValueError, match="scope does not match"):
        assignment.validate_role_scope(role)


def test_assignment_timestamp_must_be_timezone_aware() -> None:
    with pytest.raises(ValueError):
        RoleAssignment(
            role_id=uuid4(),
            scope_type=RoleScopeType.PLATFORM,
            user_id=uuid4(),
            assigned_at=datetime(2026, 1, 1),
        )


def test_assignment_is_immutable() -> None:
    assignment = RoleAssignment.create(
        role=create_platform_role(),
        user_id=uuid4(),
    )

    with pytest.raises(AttributeError):
        assignment.user_id = uuid4()  # type: ignore[misc]


def test_assignment_records_assigning_actor() -> None:
    actor_id = uuid4()

    assignment = RoleAssignment.create(
        role=create_platform_role(),
        user_id=uuid4(),
        assigned_by=actor_id,
    )

    assert assignment.assigned_by == actor_id
    assert assignment.assigned_at.tzinfo == UTC
