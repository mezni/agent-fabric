"""create llm_tenant_model_assignments table

Revision ID: 444444444444
Revises: 333333333333
Create Date: 2026-12-23 12:30:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "444444444444"
down_revision: Union[str, Sequence[str], None] = "333333333333"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "llm_tenant_model_assignments",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("logical_model_id", sa.Uuid(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.ForeignKeyConstraint(
            ["tenant_id"],
            ["tenants.id"],
        ),
        sa.ForeignKeyConstraint(
            ["logical_model_id"],
            ["llm_logical_models.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "logical_model_id"),
    )
    op.create_index(
        "ix_llm_tenant_assignments_tenant_id",
        "llm_tenant_model_assignments",
        ["tenant_id"],
    )
    op.create_index(
        "ix_llm_tenant_assignments_logical_model_id",
        "llm_tenant_model_assignments",
        ["logical_model_id"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_llm_tenant_assignments_logical_model_id",
        table_name="llm_tenant_model_assignments",
    )
    op.drop_index(
        "ix_llm_tenant_assignments_tenant_id", table_name="llm_tenant_model_assignments"
    )
    op.drop_table("llm_tenant_model_assignments")
