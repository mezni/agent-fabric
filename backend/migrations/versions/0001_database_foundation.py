"""Establish Alembic migration baseline without domain tables."""
from collections.abc import Sequence

revision: str = "0001_database_foundation"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Domain tables will be introduced in subsequent build increments.
    pass


def downgrade() -> None:
    pass
