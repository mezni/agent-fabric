from uuid import uuid4

import pytest
from pydantic import ValidationError

from agent_fabric.modules.organization.models import (
    EnvironmentType,
    WorkspaceRole,
)
from agent_fabric.modules.organization.schemas import (
    ClientCreate,
    ClientRead,
    EnvironmentCreate,
    UserCreate,
    WorkspaceCreate,
    WorkspaceMembershipCreate,
)


def test_client_create_accepts_valid_data():
    schema = ClientCreate(
        name="Acme Corporation",
        slug="acme",
    )

    assert schema.name == "Acme Corporation"
    assert schema.slug == "acme"


def test_client_create_rejects_empty_name():
    with pytest.raises(ValidationError):
        ClientCreate(name=" ", slug="acme")


def test_client_create_rejects_unknown_fields():
    with pytest.raises(ValidationError):
        ClientCreate(
            name="Acme",
            slug="acme",
            status="ACTIVE",
        )


def test_environment_create_accepts_valid_type():
    schema = EnvironmentCreate(
        name="Development",
        type=EnvironmentType.DEV,
    )

    assert schema.type == EnvironmentType.DEV


def test_workspace_create_accepts_valid_data():
    schema = WorkspaceCreate(
        name="Architecture Team",
        slug="architecture-team",
    )

    assert schema.slug == "architecture-team"


def test_user_create_validates_email():
    schema = UserCreate(
        email="architect@example.com",
        display_name="Solution Architect",
    )

    assert str(schema.email) == "architect@example.com"


def test_user_create_rejects_invalid_email():
    with pytest.raises(ValidationError):
        UserCreate(
            email="not-an-email",
            display_name="Solution Architect",
        )


def test_membership_defaults_to_viewer():
    schema = WorkspaceMembershipCreate(user_id=uuid4())

    assert schema.role == WorkspaceRole.VIEWER


def test_membership_accepts_explicit_role():
    schema = WorkspaceMembershipCreate(
        user_id=uuid4(),
        role=WorkspaceRole.ARCHITECT,
    )

    assert schema.role == WorkspaceRole.ARCHITECT


def test_client_read_supports_orm_attributes():
    class ClientObject:
        id = uuid4()
        name = "Acme"
        slug = "acme"
        status = "ACTIVE"
        created_at = "2026-12-21T10:00:00Z"
        updated_at = "2026-12-21T10:00:00Z"

    # Datetime fields must be real datetime instances, not strings.
    from datetime import datetime, timezone

    ClientObject.created_at = datetime.now(timezone.utc)
    ClientObject.updated_at = datetime.now(timezone.utc)

    result = ClientRead.model_validate(ClientObject())

    assert result.name == "Acme"
