"""create llm_model_definitions table

Revision ID: 222222222222
Revises: 111111111111
Create Date: 2026-12-23 12:10:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "222222222222"
down_revision: Union[str, Sequence[str], None] = "111111111111"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "llm_model_definitions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("provider_id", sa.Uuid(), nullable=False),
        sa.Column("model_key", sa.String(length=63), nullable=False),
        sa.Column("provider_model_name", sa.String(length=255), nullable=False),
        sa.Column("display_name", sa.String(length=200), nullable=False),
        sa.Column("capabilities", sa.Text(), nullable=False),
        sa.Column("context_window", sa.Integer(), nullable=False),
        sa.Column("max_output_tokens", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["provider_id"],
            ["llm_providers.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("provider_id", "model_key"),
    )
    op.create_index(
        "ix_llm_model_definitions_status", "llm_model_definitions", ["status"]
    )
    op.create_index(
        "ix_llm_model_definitions_provider_id", "llm_model_definitions", ["provider_id"]
    )


def downgrade() -> None:
    op.drop_index(
        "ix_llm_model_definitions_provider_id", table_name="llm_model_definitions"
    )
    op.drop_index("ix_llm_model_definitions_status", table_name="llm_model_definitions")
    op.drop_table("llm_model_definitions")
