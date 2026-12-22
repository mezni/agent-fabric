"""Establish Alembic migration baseline without domain tables."""

from typing import Sequence, Union

from alembic import op

revision: str = "0001_database_foundation"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Domain tables will be introduced in subsequent build increments.
    pass


def downgrade() -> None:
    pass
