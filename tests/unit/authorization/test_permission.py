import pytest

from agent_fabric.core.authorization import Permission, PermissionCode


def test_permission_creation() -> None:
    permission = Permission(
        code=PermissionCode("agent.create"),
        description="Create agents",
    )

    assert permission.code.value == "agent.create"
    assert permission.description == "Create agents"
    assert permission.id is not None


def test_permission_description_is_trimmed() -> None:
    permission = Permission(
        code=PermissionCode("agent.read"),
        description=" Read agents ",
    )

    assert permission.description == "Read agents"


@pytest.mark.parametrize("description", ["", "   "])
def test_empty_description_is_rejected(description: str) -> None:
    with pytest.raises(ValueError):
        Permission(
            code=PermissionCode("agent.read"),
            description=description,
        )


def test_permission_requires_permission_code() -> None:
    with pytest.raises(TypeError):
        Permission(
            code="agent.read",  # type: ignore[arg-type]
            description="Read agents",
        )
