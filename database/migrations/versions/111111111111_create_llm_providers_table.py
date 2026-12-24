"""create llm_providers table

Revision ID: 111111111111
Revises: 19d5e7a9aed0
Create Date: 2026-12-23 12:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "111111111111"
down_revision: Union[str, Sequence[str], None] = "6feacfd28036"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "llm_providers",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("provider_key", sa.String(length=63), nullable=False),
        sa.Column("display_name", sa.String(length=200), nullable=False),
        sa.Column("provider_type", sa.String(length=31), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("endpoint_reference", sa.String(), nullable=True),
        sa.Column("credential_reference", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("provider_key"),
    )
    op.create_index(
        "ix_llm_providers_provider_type", "llm_providers", ["provider_type"]
    )
    op.create_index("ix_llm_providers_status", "llm_providers", ["status"])


def downgrade() -> None:
    op.drop_index("ix_llm_providers_status", table_name="llm_providers")
    op.drop_index("ix_llm_providers_provider_type", table_name="llm_providers")
    op.drop_table("llm_providers")
