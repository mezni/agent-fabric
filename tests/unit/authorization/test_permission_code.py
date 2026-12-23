import pytest

from agent_fabric.core.authorization.value_objects import PermissionCode


def test_permission_code_is_normalized() -> None:
    code = PermissionCode(" Agent.Create ")

    assert code.value == "agent.create"


@pytest.mark.parametrize(
    "value",
    [
        "",
        "agent",
        ".agent.create",
        "agent.",
        "Agent Create",
        "agent..create",
        "agent.create!",
        "1agent.create",
    ],
)
def test_invalid_permission_code_is_rejected(value: str) -> None:
    with pytest.raises(ValueError):
        PermissionCode(value)


def test_permission_code_is_immutable() -> None:
    code = PermissionCode("agent.read")

    with pytest.raises(AttributeError):
        code.value = "agent.write"  # type: ignore[misc]


def test_permission_code_length_is_limited() -> None:
    with pytest.raises(ValueError):
        PermissionCode("a" * 101)
