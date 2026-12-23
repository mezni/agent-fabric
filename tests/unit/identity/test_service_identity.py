import pytest

from agent_fabric.core.identity import (
    ServiceIdentity,
    ServiceIdentityStatus,
)


def test_service_identity_creation() -> None:
    identity = ServiceIdentity(name="GitHub Integration")

    assert identity.name == "GitHub Integration"
    assert identity.status == ServiceIdentityStatus.ACTIVE


def test_service_identity_normalizes_name() -> None:
    identity = ServiceIdentity(name="  GitHub Integration  ")

    assert identity.name == "GitHub Integration"


def test_service_identity_rejects_empty_name() -> None:
    with pytest.raises(ValueError, match="cannot be empty"):
        ServiceIdentity(name=" ")


def test_service_identity_rejects_long_name() -> None:
    with pytest.raises(ValueError, match="150 characters"):
        ServiceIdentity(name="A" * 151)


def test_service_identity_can_be_disabled() -> None:
    identity = ServiceIdentity(name="GitHub Integration")

    identity.disable()

    assert identity.status == ServiceIdentityStatus.DISABLED


def test_service_identity_can_be_activated() -> None:
    identity = ServiceIdentity(
        name="GitHub Integration",
        status=ServiceIdentityStatus.DISABLED,
    )

    identity.activate()

    assert identity.status == ServiceIdentityStatus.ACTIVE


def test_service_identity_can_be_renamed() -> None:
    identity = ServiceIdentity(name="Old Name")

    identity.rename("New Name")

    assert identity.name == "New Name"


def test_service_identity_rejects_empty_rename() -> None:
    identity = ServiceIdentity(name="Integration")

    with pytest.raises(ValueError, match="cannot be empty"):
        identity.rename(" ")
