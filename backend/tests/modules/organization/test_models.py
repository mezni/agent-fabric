
from sqlalchemy.orm import configure_mappers

from agent_fabric.modules.organization.models import (
    Client,
    Environment,
    User,
    Workspace,
    WorkspaceMembership,
)


def test_organization_models_are_registered():
    configure_mappers()

    assert Client.__tablename__ == "clients"
    assert Environment.__tablename__ == "environments"
    assert Workspace.__tablename__ == "workspaces"
    assert User.__tablename__ == "users"
    assert WorkspaceMembership.__tablename__ == "workspace_memberships"


def test_workspace_has_composite_client_environment_foreign_key():
    constraints = Workspace.__table__.foreign_key_constraints

    composite_constraints = [
        constraint
        for constraint in constraints
        if constraint.name == "fk_workspaces_client_environment"
    ]

    assert len(composite_constraints) == 1

    constraint = composite_constraints[0]

    assert [column.name for column in constraint.columns] == [
        "client_id",
        "environment_id",
    ]
    assert [element.target_fullname for element in constraint.elements] == [
        "environments.client_id",
        "environments.id",
    ]


def test_workspace_membership_is_unique_per_user_and_workspace():
    constraints = WorkspaceMembership.__table__.constraints

    unique_constraints = {
        constraint.name
        for constraint in constraints
        if constraint.__class__.__name__ == "UniqueConstraint"
    }

    assert "uq_workspace_memberships_workspace_user" in unique_constraints


def test_environment_has_unique_client_type_constraint():
    constraints = Environment.__table__.constraints

    unique_constraints = {
        constraint.name
        for constraint in constraints
        if constraint.__class__.__name__ == "UniqueConstraint"
    }

    assert "uq_environments_client_type" in unique_constraints

