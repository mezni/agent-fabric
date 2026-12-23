import asyncio
from uuid import UUID, uuid4

from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
)
from agent_fabric.core.authorization.entities.role import Role
from agent_fabric.core.authorization.entities.role_assignment import RoleAssignment
from agent_fabric.core.authorization.enums.authorization_reason import (
    AuthorizationReason,
)
from agent_fabric.core.authorization.enums.role_scope_type import RoleScopeType
from agent_fabric.core.authorization.services.authorization_service import (
    AuthorizationService,
)
from agent_fabric.core.authorization.value_objects.authorization_scope import (
    AuthorizationScope,
)
from agent_fabric.core.authorization.value_objects.permission_code import (
    PermissionCode,
)


class FakeAuthorizationRepository:
    def __init__(
        self,
        assignments: list[RoleAssignment] | None = None,
        roles: dict[UUID, Role] | None = None,
    ) -> None:
        self.assignments = assignments or []
        self.roles = roles or {}

    async def get_user_assignments(self, user_id: UUID) -> list[RoleAssignment]:
        return [item for item in self.assignments if item.user_id == user_id]

    async def get_service_identity_assignments(
        self, service_identity_id: UUID
    ) -> list[RoleAssignment]:
        return [
            item
            for item in self.assignments
            if item.service_identity_id == service_identity_id
        ]

    async def get_role(self, role_id: UUID) -> Role | None:
        return self.roles.get(role_id)


def make_role(
    scope_type: RoleScopeType,
    permissions: set[PermissionCode],
) -> Role:
    return Role(
        name="Test Role",
        scope_type=scope_type,
        description="Authorization test role",
        permission_codes=frozenset(permissions),
    )


def make_user_assignment(
    user_id: UUID,
    role: Role,
    scope_id: UUID | None = None,
) -> RoleAssignment:
    return RoleAssignment.create(
        role=role,
        user_id=user_id,
        assigned_by=uuid4(),
        scope_id=scope_id,
    )


def test_authorize_user_with_matching_permission() -> None:
    async def scenario() -> None:
        user_id = uuid4()
        permission = PermissionCode("agent.create")
        role = make_role(RoleScopeType.TENANT, {permission})
        tenant_id = uuid4()
        assignment = make_user_assignment(user_id, role, tenant_id)

        repository = FakeAuthorizationRepository(
            assignments=[assignment],
            roles={role.id: role},
        )
        service = AuthorizationService(repository)

        decision = await service.authorize(
            AuthenticatedPrincipal.user(user_id),
            permission,
            AuthorizationScope(RoleScopeType.TENANT, tenant_id),
        )

        assert decision.allowed is True
        assert decision.reason is AuthorizationReason.PERMISSION_GRANTED

    asyncio.run(scenario())


def test_deny_when_permission_is_not_assigned() -> None:
    async def scenario() -> None:
        user_id = uuid4()
        role = make_role(
            RoleScopeType.PLATFORM,
            {PermissionCode("agent.read")},
        )
        assignment = make_user_assignment(user_id, role)

        service = AuthorizationService(
            FakeAuthorizationRepository(
                assignments=[assignment],
                roles={role.id: role},
            )
        )

        decision = await service.authorize(
            AuthenticatedPrincipal.user(user_id),
            PermissionCode("agent.delete"),
            AuthorizationScope(RoleScopeType.PLATFORM),
        )

        assert decision.allowed is False
        assert decision.reason is AuthorizationReason.PERMISSION_NOT_GRANTED

    asyncio.run(scenario())


def test_deny_when_tenant_scope_does_not_match() -> None:
    async def scenario() -> None:
        user_id = uuid4()
        role = make_role(
            RoleScopeType.TENANT,
            {PermissionCode("agent.create")},
        )
        assigned_tenant = uuid4()
        requested_tenant = uuid4()
        assignment = make_user_assignment(user_id, role, assigned_tenant)

        service = AuthorizationService(
            FakeAuthorizationRepository(
                assignments=[assignment],
                roles={role.id: role},
            )
        )

        decision = await service.authorize(
            AuthenticatedPrincipal.user(user_id),
            PermissionCode("agent.create"),
            AuthorizationScope(RoleScopeType.TENANT, requested_tenant),
        )

        assert decision.allowed is False
        assert decision.reason is AuthorizationReason.SCOPE_MISMATCH

    asyncio.run(scenario())


def test_platform_role_does_not_implicitly_grant_tenant_access() -> None:
    async def scenario() -> None:
        user_id = uuid4()
        role = make_role(
            RoleScopeType.PLATFORM,
            {PermissionCode("agent.create")},
        )
        assignment = make_user_assignment(user_id, role)

        service = AuthorizationService(
            FakeAuthorizationRepository(
                assignments=[assignment],
                roles={role.id: role},
            )
        )

        decision = await service.authorize(
            AuthenticatedPrincipal.user(user_id),
            PermissionCode("agent.create"),
            AuthorizationScope(RoleScopeType.TENANT, uuid4()),
        )

        assert decision.allowed is False
        assert decision.reason is AuthorizationReason.SCOPE_MISMATCH

    asyncio.run(scenario())


def test_deny_when_no_assignments_exist() -> None:
    async def scenario() -> None:
        service = AuthorizationService(FakeAuthorizationRepository())

        decision = await service.authorize(
            AuthenticatedPrincipal.user(uuid4()),
            PermissionCode("agent.create"),
            AuthorizationScope(RoleScopeType.PLATFORM),
        )

        assert decision.allowed is False
        assert decision.reason is AuthorizationReason.NO_ROLE_ASSIGNMENT

    asyncio.run(scenario())


def test_deny_when_assigned_role_is_missing() -> None:
    async def scenario() -> None:
        user_id = uuid4()
        role = make_role(
            RoleScopeType.PLATFORM,
            {PermissionCode("agent.create")},
        )
        assignment = make_user_assignment(user_id, role)

        service = AuthorizationService(
            FakeAuthorizationRepository(assignments=[assignment])
        )

        decision = await service.authorize(
            AuthenticatedPrincipal.user(user_id),
            PermissionCode("agent.create"),
            AuthorizationScope(RoleScopeType.PLATFORM),
        )

        assert decision.allowed is False
        assert decision.reason is AuthorizationReason.ROLE_NOT_FOUND

    asyncio.run(scenario())
