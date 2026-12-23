"""Authorization security tests."""

import asyncio
from uuid import uuid4

import pytest

from agent_fabric.core.authorization.enums.role_scope_type import RoleScopeType
from agent_fabric.core.authorization.enums.authorization_reason import (
    AuthorizationReason,
)
from agent_fabric.core.authorization.value_objects.authorization_scope import (
    AuthorizationScope,
)
from agent_fabric.core.authorization.value_objects.permission_code import (
    PermissionCode,
)
from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
)
from agent_fabric.core.authorization.services.authorization_service import (
    AuthorizationService,
)


class FakeRole:
    """Minimal role object for test fixtures."""

    def __init__(self, role_id, permissions, scope_type, scope_id=None):
        self.id = role_id
        self.permissions = permissions
        self.scope_type = scope_type
        self.scope_id = scope_id

    def has_permission(self, permission):
        """Check if the role has the given permission."""
        return permission in self.permissions


class FakeAssignment:
    """Minimal assignment object for test fixtures."""

    def __init__(
        self,
        principal_id,
        role,
        scope_type,
        scope_id=None,
        user_id=None,
        service_identity_id=None,
        role_id=None,
    ):
        self.principal_id = principal_id
        self.role = role
        self.scope_type = scope_type
        # Platform scope must not have a scope_id per AuthorizationScope rules
        # Tenant scope requires a scope_id
        self.scope_id = scope_id
        # Use the provided user_id or a consistent default
        self.user_id = user_id if user_id is not None else principal_id
        self.service_identity_id = service_identity_id
        self.role_id = role_id if role_id is not None else role.id

    def validate_role_scope(self, role):
        """Validate that the assignment's scope matches the role's scope."""
        return self.scope_type is role.scope_type and self.scope_id == role.scope_id


def make_role(scope_type, permissions, scope_id=None):
    """Helper to create a FakeRole."""
    return FakeRole(
        role_id=uuid4(),
        permissions=permissions,
        scope_type=scope_type,
        scope_id=scope_id,
    )


def make_user_assignment(user_id, role, scope_id=None):
    """Helper to create a user assignment."""
    return FakeAssignment(
        principal_id=user_id,
        role=role,
        scope_type=RoleScopeType.PLATFORM,
        scope_id=scope_id,
    )


# A simple in-memory repository for tests
class FakeAuthorizationRepository:
    def __init__(self, assignments, roles):
        self._assignments = assignments  # list of FakeAssignment
        self._roles = roles  # dict of role_id -> FakeRole

    async def get_assignments_for_principal(self, principal_id, scope_type):
        """Return assignments matching principal and scope."""
        return [
            a
            for a in self._assignments
            if a.principal_id == principal_id and a.scope_type == scope_type
        ]

    async def get_user_assignments(self, principal_id):
        """Return assignments for a user principal."""
        return [
            a
            for a in self._assignments
            if a.principal_id == principal_id and a.scope_type == RoleScopeType.PLATFORM
        ]

    async def get_service_identity_assignments(self, principal_id):
        """Return assignments for a service identity principal."""
        return [
            a
            for a in self._assignments
            if a.principal_id == principal_id and a.scope_type == RoleScopeType.PLATFORM
        ]

    async def get_role(self, role_id):
        return self._roles.get(role_id)


@pytest.mark.asyncio
async def test_user_cannot_use_another_users_role_assignment():
    """A user cannot use another user's role assignment."""
    user_id_1 = uuid4()
    user_id_2 = uuid4()
    permission = PermissionCode("agent.create")

    role = make_role(RoleScopeType.PLATFORM, {permission})
    assignment_1 = make_user_assignment(user_id_1, role)
    assignment_2 = make_user_assignment(user_id_2, role)

    repository = FakeAuthorizationRepository(
        assignments=[assignment_1], roles={role.id: role}
    )

    service = AuthorizationService(repository)

    # user_2 should NOT be able to use user_1's assignment
    decision = await service.authorize(
        AuthenticatedPrincipal.user(user_id_2),
        permission,
        AuthorizationScope(RoleScopeType.PLATFORM),
    )

    assert decision.allowed is False
    # The reason should reflect no role assignment for user_2


@pytest.mark.asyncio
async def test_service_identity_cannot_inherit_users_role():
    """A service identity cannot inherit a user's role assignment."""
    user_id = uuid4()
    service_id = uuid4()
    permission = PermissionCode("agent.create")

    role = make_role(RoleScopeType.PLATFORM, {permission})
    assignment = make_user_assignment(user_id, role)

    repository = FakeAuthorizationRepository(
        assignments=[assignment], roles={role.id: role}
    )

    service = AuthorizationService(repository)

    decision = await service.authorize(
        AuthenticatedPrincipal.service_identity(service_id),
        permission,
        AuthorizationScope(RoleScopeType.PLATFORM),
    )

    assert decision.allowed is False
    assert decision.reason is AuthorizationReason.NO_ROLE_ASSIGNMENT


@pytest.mark.asyncio
async def test_user_cannot_access_another_tenants_resources():
    """A user cannot access another tenant's resources."""
    tenant_a_user = uuid4()
    tenant_b_user = uuid4()
    permission = PermissionCode("tenant.read")

    scope_id = uuid4()
    role_tenant_a = make_role(RoleScopeType.TENANT, {permission}, scope_id=scope_id)
    role_tenant_b = make_role(RoleScopeType.TENANT, {permission}, scope_id=scope_id)

    assignment_a = FakeAssignment(
        principal_id=tenant_a_user,
        role=role_tenant_a,
        scope_type=RoleScopeType.TENANT,
        scope_id=scope_id,
    )
    assignment_b = FakeAssignment(
        principal_id=tenant_b_user,
        role=role_tenant_b,
        scope_type=RoleScopeType.TENANT,
        scope_id=scope_id,
    )

    repository = FakeAuthorizationRepository(
        assignments=[assignment_a], roles={role_tenant_a.id: role_tenant_a}
    )

    service = AuthorizationService(repository)

    # tenant_b_user should not access tenant_a's resources
    decision = await service.authorize(
        AuthenticatedPrincipal.user(tenant_b_user),
        permission,
        AuthorizationScope(RoleScopeType.TENANT, scope_id=scope_id),
    )

    assert decision.allowed is False


@pytest.mark.asyncio
async def test_tenant_role_cannot_authorize_platform_operation():
    """A tenant role cannot authorize a platform operation."""
    user_id = uuid4()
    permission = PermissionCode("agent.create")

    role = make_role(RoleScopeType.TENANT, {permission})

    assignment = FakeAssignment(
        principal_id=user_id,
        role=role,
        scope_type=RoleScopeType.TENANT,
    )

    repository = FakeAuthorizationRepository(
        assignments=[assignment], roles={role.id: role}
    )

    service = AuthorizationService(repository)

    decision = await service.authorize(
        AuthenticatedPrincipal.user(user_id),
        permission,
        AuthorizationScope(RoleScopeType.PLATFORM),
    )

    assert decision.allowed is False


@pytest.mark.asyncio
async def test_platform_role_cannot_authorize_tenant_operations_implicitly():
    """A platform role cannot authorize tenant operations implicitly."""
    user_id = uuid4()
    permission = PermissionCode("tenant.read")

    role = make_role(RoleScopeType.PLATFORM, {permission})

    assignment = FakeAssignment(
        principal_id=user_id,
        role=role,
        scope_type=RoleScopeType.PLATFORM,
    )

    repository = FakeAuthorizationRepository(
        assignments=[assignment], roles={role.id: role}
    )

    service = AuthorizationService(repository)

    decision = await service.authorize(
        AuthenticatedPrincipal.user(user_id),
        permission,
        AuthorizationScope(RoleScopeType.TENANT, scope_id=uuid4()),
    )

    assert decision.allowed is False


@pytest.mark.asyncio
async def test_role_without_requested_permission_is_denied():
    """A role without the requested permission is denied."""
    user_id = uuid4()
    wrong_permission = PermissionCode("agent.delete")
    right_permission = PermissionCode("agent.create")

    role = make_role(RoleScopeType.PLATFORM, {wrong_permission})

    assignment = FakeAssignment(
        principal_id=user_id,
        role=role,
        scope_type=RoleScopeType.PLATFORM,
    )

    repository = FakeAuthorizationRepository(
        assignments=[assignment], roles={role.id: role}
    )

    service = AuthorizationService(repository)

    decision = await service.authorize(
        AuthenticatedPrincipal.user(user_id),
        right_permission,
        AuthorizationScope(RoleScopeType.PLATFORM),
    )

    assert decision.allowed is False


@pytest.mark.asyncio
async def test_missing_role_is_denied():
    """A missing role is denied."""
    user_id = uuid4()
    permission = PermissionCode("agent.create")

    # No assignments at all

    repository = FakeAuthorizationRepository(assignments=[], roles={})

    service = AuthorizationService(repository)

    decision = await service.authorize(
        AuthenticatedPrincipal.user(user_id),
        permission,
        AuthorizationScope(RoleScopeType.PLATFORM),
    )

    assert decision.allowed is False
    assert decision.reason is AuthorizationReason.NO_ROLE_ASSIGNMENT


@pytest.mark.asyncio
async def test_multiple_roles_one_matching_grants():
    """Multiple roles: one matching role can grant the permission."""
    user_id = uuid4()
    permission = PermissionCode("agent.create")

    role1 = make_role(RoleScopeType.PLATFORM, {PermissionCode("agent.delete")})
    role2 = make_role(RoleScopeType.PLATFORM, {permission})

    assignment1 = FakeAssignment(
        principal_id=user_id, role=role1, scope_type=RoleScopeType.PLATFORM
    )
    assignment2 = FakeAssignment(
        principal_id=user_id, role=role2, scope_type=RoleScopeType.PLATFORM
    )

    repository = FakeAuthorizationRepository(
        assignments=[assignment1, assignment2],
        roles={role1.id: role1, role2.id: role2},
    )

    service = AuthorizationService(repository)

    decision = await service.authorize(
        AuthenticatedPrincipal.user(user_id),
        permission,
        AuthorizationScope(RoleScopeType.PLATFORM),
    )

    assert decision.allowed is True


@pytest.mark.asyncio
async def test_no_assignments_always_means_denial():
    """No assignments always means denial."""
    user_id = uuid4()
    permission = PermissionCode("agent.create")

    repository = FakeAuthorizationRepository(
        assignments=[],
        roles={},
    )

    service = AuthorizationService(repository)

    decision = await service.authorize(
        AuthenticatedPrincipal.user(user_id),
        permission,
        AuthorizationScope(RoleScopeType.PLATFORM),
    )

    assert decision.allowed is False
    assert decision.reason is AuthorizationReason.NO_ROLE_ASSIGNMENT


@pytest.mark.asyncio
async def test_user_assignment_does_not_authorize_service_identity() -> None:
    """Test case: user assignment does not authorize service identity."""
    from uuid import uuid4

    from agent_fabric.core.authentication.entities.authenticated_principal import (
        AuthenticatedPrincipal,
    )
    from agent_fabric.core.authorization.enums.authorization_reason import (
        AuthorizationReason,
    )
    from agent_fabric.core.authorization.enums.role_scope_type import (
        RoleScopeType,
    )
    from agent_fabric.core.authorization.services.authorization_service import (
        AuthorizationService,
    )
    from agent_fabric.core.authorization.value_objects.authorization_scope import (
        AuthorizationScope,
    )
    from agent_fabric.core.authorization.value_objects.permission_code import (
        PermissionCode,
    )

    user_id = uuid4()
    service_id = uuid4()
    permission = PermissionCode("agent.create")

    role = make_role(RoleScopeType.PLATFORM, {permission})
    assignment = make_user_assignment(user_id, role)

    repository = FakeAuthorizationRepository(
        assignments=[assignment],
        roles={role.id: role},
    )

    service = AuthorizationService(repository)

    decision = await service.authorize(
        AuthenticatedPrincipal.service_identity(service_id),
        permission,
        AuthorizationScope(RoleScopeType.PLATFORM),
    )

    assert decision.allowed is False
    assert decision.reason is AuthorizationReason.NO_ROLE_ASSIGNMENT
