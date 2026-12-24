"""create llm_logical_models table

Revision ID: 333333333333
Revises: 222222222222
Create Date: 2026-12-23 12:20:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "333333333333"
down_revision: Union[str, Sequence[str], None] = "222222222222"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "llm_logical_models",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("reference", sa.String(length=127), nullable=False),
        sa.Column("display_name", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("model_id", sa.Uuid(), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("reference"),
    )
    op.create_index("ix_llm_logical_models_status", "llm_logical_models", ["status"])


def downgrade() -> None:
    op.drop_index("ix_llm_logical_models_status", table_name="llm_logical_models")
    op.drop_table("llm_logical_models")
