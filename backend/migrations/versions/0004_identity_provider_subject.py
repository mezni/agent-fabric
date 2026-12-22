"""Enforce uniqueness of external identity-provider subjects.

Revision ID: 0004_identity_subject
Revises: 0003_tenant_rls
"""
from alembic import op

revision = "0004_identity_subject"
down_revision = "0003_tenant_rls"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_unique_constraint(
        "uq_users_provider_subject",
        "users",
        ["identity_provider", "external_subject"],
    )


def downgrade() -> None:
    op.drop_constraint("uq_users_provider_subject", "users", type_="unique")
