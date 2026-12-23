import pytest

from agent_fabric.core.authorization import (
    PermissionCode,
    Role,
    RoleScopeType,
)


def create_role() -> Role:
    return Role(
        name="Agent Administrator",
        scope_type=RoleScopeType.TENANT,
        description="Manages tenant agents",
    )


def test_role_creation() -> None:
    role = create_role()

    assert role.name == "Agent Administrator"
    assert role.scope_type == RoleScopeType.TENANT
    assert role.permission_codes == frozenset()


def test_role_name_is_trimmed() -> None:
    role = Role(
        name=" Agent Reader ",
        scope_type=RoleScopeType.PLATFORM,
    )

    assert role.name == "Agent Reader"


@pytest.mark.parametrize("name", ["", "   "])
def test_empty_role_name_is_rejected(name: str) -> None:
    with pytest.raises(ValueError):
        Role(name=name, scope_type=RoleScopeType.PLATFORM)


def test_role_can_grant_permission() -> None:
    role = create_role()
    permission = PermissionCode("agent.create")

    role.grant_permission(permission)

    assert role.has_permission(permission)


def test_granting_same_permission_does_not_duplicate_it() -> None:
    role = create_role()
    permission = PermissionCode("agent.create")

    role.grant_permission(permission)
    role.grant_permission(permission)

    assert role.permission_codes == frozenset({permission})


def test_role_can_revoke_permission() -> None:
    permission = PermissionCode("agent.delete")
    role = Role(
        name="Agent Administrator",
        scope_type=RoleScopeType.TENANT,
        permission_codes=frozenset({permission}),
    )

    role.revoke_permission(permission)

    assert not role.has_permission(permission)


def test_role_can_be_renamed() -> None:
    role = create_role()

    role.rename("Workflow Administrator")

    assert role.name == "Workflow Administrator"


def test_role_description_can_be_updated() -> None:
    role = create_role()

    role.update_description("Manages workflows")

    assert role.description == "Manages workflows"


def test_role_permissions_cannot_be_mutated_directly() -> None:
    role = create_role()
    permission = PermissionCode("agent.read")

    with pytest.raises(AttributeError):
        role.permission_codes.add(permission)  # type: ignore[attr-defined]


def test_role_rejects_invalid_permission_type() -> None:
    role = create_role()

    with pytest.raises(TypeError):
        role.grant_permission("agent.read")  # type: ignore[arg-type]
