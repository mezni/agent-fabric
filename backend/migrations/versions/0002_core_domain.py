"""Create core organization, identity and authorization domain tables."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0002_core_domain"
down_revision: Union[str, None] = "0001_database_foundation"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    uuid = postgresql.UUID(as_uuid=True)
    timestamp = sa.DateTime(timezone=True)
    op.create_table(
        "clients",
        sa.Column("id", uuid, primary_key=True),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("slug", sa.String(80), nullable=False),
        sa.Column("status", sa.String(24), server_default="active", nullable=False),
        sa.Column("created_at", timestamp, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", timestamp, server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("slug", name="uq_clients_slug"),
    )
    op.create_table(
        "users",
        sa.Column("id", uuid, primary_key=True),
        sa.Column("email", sa.String(320), nullable=False),
        sa.Column("display_name", sa.String(160), nullable=False),
        sa.Column("identity_provider", sa.String(80), server_default="local", nullable=False),
        sa.Column("external_subject", sa.String(255)),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("created_at", timestamp, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", timestamp, server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("email", name="uq_users_email"),
    )
    op.create_table(
        "teams",
        sa.Column("id", uuid, primary_key=True),
        sa.Column(
            "client_id", uuid, sa.ForeignKey("clients.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("slug", sa.String(80), nullable=False),
        sa.Column("status", sa.String(24), server_default="active", nullable=False),
        sa.Column("created_at", timestamp, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", timestamp, server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("client_id", "slug", name="uq_teams_client_slug"),
    )
    op.create_index("ix_teams_client_id", "teams", ["client_id"])
    op.create_table(
        "memberships",
        sa.Column("id", uuid, primary_key=True),
        sa.Column(
            "client_id", uuid, sa.ForeignKey("clients.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("user_id", uuid, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("status", sa.String(24), server_default="active", nullable=False),
        sa.Column("created_at", timestamp, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", timestamp, server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("client_id", "user_id", name="uq_memberships_client_user"),
    )
    op.create_index("ix_memberships_client_id", "memberships", ["client_id"])
    op.create_index("ix_memberships_user_id", "memberships", ["user_id"])
    op.create_table(
        "team_memberships",
        sa.Column("id", uuid, primary_key=True),
        sa.Column("team_id", uuid, sa.ForeignKey("teams.id", ondelete="CASCADE"), nullable=False),
        sa.Column(
            "membership_id",
            uuid,
            sa.ForeignKey("memberships.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("created_at", timestamp, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", timestamp, server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("team_id", "membership_id", name="uq_team_memberships_team_membership"),
    )
    op.create_index("ix_team_memberships_team_id", "team_memberships", ["team_id"])
    op.create_index("ix_team_memberships_membership_id", "team_memberships", ["membership_id"])
    op.create_table(
        "roles",
        sa.Column("id", uuid, primary_key=True),
        sa.Column("key", sa.String(80), nullable=False),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("description", sa.String(500)),
        sa.Column("scope", sa.String(16), nullable=False),
        sa.Column("client_id", uuid, sa.ForeignKey("clients.id", ondelete="CASCADE")),
        sa.Column("team_id", uuid, sa.ForeignKey("teams.id", ondelete="CASCADE")),
        sa.Column("is_system", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("created_at", timestamp, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", timestamp, server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("scope IN ('platform', 'client', 'team')", name="ck_roles_scope"),
        sa.CheckConstraint(
            "(scope = 'platform' AND client_id IS NULL AND team_id IS NULL) OR (scope = 'client' AND client_id IS NOT NULL AND team_id IS NULL) OR (scope = 'team' AND client_id IS NOT NULL AND team_id IS NOT NULL)",
            name="ck_roles_scope_owner",
        ),
        sa.UniqueConstraint(
            "scope", "client_id", "team_id", "key", name="uq_roles_scope_owner_key"
        ),
    )
    op.create_index("ix_roles_client_id", "roles", ["client_id"])
    op.create_index("ix_roles_team_id", "roles", ["team_id"])
    op.create_table(
        "permissions",
        sa.Column("id", uuid, primary_key=True),
        sa.Column("key", sa.String(120), nullable=False),
        sa.Column("description", sa.String(500)),
        sa.Column("created_at", timestamp, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", timestamp, server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("key", name="uq_permissions_key"),
    )
    op.create_table(
        "role_permissions",
        sa.Column("id", uuid, primary_key=True),
        sa.Column("role_id", uuid, sa.ForeignKey("roles.id", ondelete="CASCADE"), nullable=False),
        sa.Column(
            "permission_id",
            uuid,
            sa.ForeignKey("permissions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("created_at", timestamp, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", timestamp, server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("role_id", "permission_id", name="uq_role_permissions_pair"),
    )
    op.create_index("ix_role_permissions_role_id", "role_permissions", ["role_id"])
    op.create_index("ix_role_permissions_permission_id", "role_permissions", ["permission_id"])
    op.create_table(
        "role_assignments",
        sa.Column("id", uuid, primary_key=True),
        sa.Column(
            "membership_id",
            uuid,
            sa.ForeignKey("memberships.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("role_id", uuid, sa.ForeignKey("roles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("assigned_by_user_id", uuid, sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("created_at", timestamp, server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", timestamp, server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("membership_id", "role_id", name="uq_role_assignments_membership_role"),
    )
    op.create_index("ix_role_assignments_membership_id", "role_assignments", ["membership_id"])
    op.create_index("ix_role_assignments_role_id", "role_assignments", ["role_id"])


def downgrade() -> None:
    for table in (
        "role_assignments",
        "role_permissions",
        "permissions",
        "roles",
        "team_memberships",
        "memberships",
        "teams",
        "users",
        "clients",
    ):
        op.drop_table(table)
