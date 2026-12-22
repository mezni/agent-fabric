"""Enable PostgreSQL row-level security for tenant-owned domain tables.

Revision ID: 0003_tenant_rls
Revises: 0002_core_domain
"""

from alembic import op

revision = "0003_tenant_rls"
down_revision = "0002_core_domain"
branch_labels = None
depends_on = None


# Policies fail closed when app.current_client_id is unset or empty.
# The application database role must not be a superuser and must not have
# BYPASSRLS. FORCE ROW LEVEL SECURITY also subjects the table owner to RLS.
def upgrade() -> None:
    op.execute("""
        CREATE OR REPLACE FUNCTION app_current_client_id()
        RETURNS uuid
        LANGUAGE sql
        STABLE
        AS $$
            SELECT NULLIF(current_setting('app.current_client_id', true), '')::uuid
        $$;
    """)

    # Direct tenant key tables.
    for table in ("clients", "teams", "memberships"):
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")

    op.execute("""
        CREATE POLICY tenant_clients_isolation ON clients
        USING (id = app_current_client_id())
        WITH CHECK (id = app_current_client_id())
    """)
    op.execute("""
        CREATE POLICY tenant_teams_isolation ON teams
        USING (client_id = app_current_client_id())
        WITH CHECK (client_id = app_current_client_id())
    """)
    op.execute("""
        CREATE POLICY tenant_memberships_isolation ON memberships
        USING (client_id = app_current_client_id())
        WITH CHECK (client_id = app_current_client_id())
    """)

    # Team membership is visible only when both its team and membership
    # belong to the active tenant.
    op.execute("ALTER TABLE team_memberships ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE team_memberships FORCE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY tenant_team_memberships_isolation ON team_memberships
        USING (
            EXISTS (
                SELECT 1 FROM teams t
                WHERE t.id = team_memberships.team_id
                  AND t.client_id = app_current_client_id()
            )
            AND EXISTS (
                SELECT 1 FROM memberships m
                WHERE m.id = team_memberships.membership_id
                  AND m.client_id = app_current_client_id()
            )
        )
        WITH CHECK (
            EXISTS (
                SELECT 1 FROM teams t
                WHERE t.id = team_memberships.team_id
                  AND t.client_id = app_current_client_id()
            )
            AND EXISTS (
                SELECT 1 FROM memberships m
                WHERE m.id = team_memberships.membership_id
                  AND m.client_id = app_current_client_id()
            )
        )
    """)

    # Platform roles are globally readable; client/team roles are scoped.
    op.execute("ALTER TABLE roles ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE roles FORCE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY tenant_roles_isolation ON roles
        USING (
            scope = 'platform'
            OR (scope = 'client' AND client_id = app_current_client_id())
            OR (
                scope = 'team'
                AND client_id = app_current_client_id()
                AND EXISTS (
                    SELECT 1 FROM teams t
                    WHERE t.id = roles.team_id
                      AND t.client_id = app_current_client_id()
                )
            )
        )
        WITH CHECK (
            (scope = 'client' AND client_id = app_current_client_id())
            OR (
                scope = 'team'
                AND client_id = app_current_client_id()
                AND EXISTS (
                    SELECT 1 FROM teams t
                    WHERE t.id = roles.team_id
                      AND t.client_id = app_current_client_id()
                )
            )
        )
    """)

    # Role assignments are scoped through the membership and role.
    op.execute("ALTER TABLE role_assignments ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE role_assignments FORCE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY tenant_role_assignments_isolation ON role_assignments
        USING (
            EXISTS (
                SELECT 1 FROM memberships m
                WHERE m.id = role_assignments.membership_id
                  AND m.client_id = app_current_client_id()
            )
            AND EXISTS (
                SELECT 1 FROM roles r
                WHERE r.id = role_assignments.role_id
                  AND (
                    (r.scope = 'client' AND r.client_id = app_current_client_id())
                    OR (
                        r.scope = 'team'
                        AND r.client_id = app_current_client_id()
                        AND EXISTS (
                            SELECT 1 FROM team_memberships tm
                            WHERE tm.membership_id = role_assignments.membership_id
                              AND tm.team_id = r.team_id
                        )
                    )
                  )
            )
        )
        WITH CHECK (
            EXISTS (
                SELECT 1 FROM memberships m
                WHERE m.id = role_assignments.membership_id
                  AND m.client_id = app_current_client_id()
            )
            AND EXISTS (
                SELECT 1 FROM roles r
                WHERE r.id = role_assignments.role_id
                  AND (
                    (r.scope = 'client' AND r.client_id = app_current_client_id())
                    OR (
                        r.scope = 'team'
                        AND r.client_id = app_current_client_id()
                        AND EXISTS (
                            SELECT 1 FROM team_memberships tm
                            WHERE tm.membership_id = role_assignments.membership_id
                              AND tm.team_id = r.team_id
                        )
                    )
                  )
            )
        )
    """)

    # Role-permission links are visible only when the associated role is
    # visible under the current tenant context.
    op.execute("ALTER TABLE role_permissions ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE role_permissions FORCE ROW LEVEL SECURITY")
    op.execute("""
        CREATE POLICY tenant_role_permissions_isolation ON role_permissions
        USING (
            EXISTS (SELECT 1 FROM roles r WHERE r.id = role_permissions.role_id)
        )
        WITH CHECK (
            EXISTS (SELECT 1 FROM roles r WHERE r.id = role_permissions.role_id)
        )
    """)


def downgrade() -> None:
    for table, policy in (
        ("role_permissions", "tenant_role_permissions_isolation"),
        ("role_assignments", "tenant_role_assignments_isolation"),
        ("roles", "tenant_roles_isolation"),
        ("team_memberships", "tenant_team_memberships_isolation"),
        ("memberships", "tenant_memberships_isolation"),
        ("teams", "tenant_teams_isolation"),
        ("clients", "tenant_clients_isolation"),
    ):
        op.execute(f"DROP POLICY IF EXISTS {policy} ON {table}")
        op.execute(f"ALTER TABLE {table} NO FORCE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {table} DISABLE ROW LEVEL SECURITY")
    op.execute("DROP FUNCTION IF EXISTS app_current_client_id()")
