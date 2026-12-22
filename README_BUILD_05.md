# BUILD-05 — Tenant Isolation and Database Security

## Scope
- PostgreSQL Row-Level Security (RLS) migration for tenant-owned tables.
- Transaction-local tenant context helper.
- Fail-closed behavior when no tenant context is set.
- Policies for clients, teams, memberships, team memberships, tenant roles,
  role assignments and role-permission links.

## Apply
From repository root, ensure PostgreSQL is running and the backend `.env`
contains the correct database URL.

```bash
cd backend
uv sync --all-groups
uv run alembic upgrade head
uv run alembic current
```

Expected head: `0003_tenant_rls`.

## Application usage
Set tenant context inside the same transaction and connection used for
tenant-protected queries:

```python
from agent_fabric.security.tenant_context import set_tenant_context

async with session.begin():
    await set_tenant_context(session, client_id)
    # Execute tenant-scoped queries here.
```

Do not set tenant context from an untrusted request parameter alone.
Resolve and authorize the client membership first, then set the verified
client ID. Never reuse a session/transaction across tenant contexts.

## Critical database role requirements
The runtime database role must:
- Not be a PostgreSQL superuser.
- Not have the `BYPASSRLS` attribute.
- Have only the required schema/table privileges.
- Not be used for schema migrations if migrations require table ownership.

Use a separate migration/owner role for Alembic in production. The RLS
policies are not a substitute for API authorization or tenant-scoped
repository queries.

## Limitations / follow-up
- `users` and `permissions` are global identity/catalog tables in this
  increment; they do not receive tenant RLS policies.
- Platform roles are globally readable but cannot be assigned through the
  tenant role-assignment policy.
- Validate the migration and policies against PostgreSQL before production.
- Add PostgreSQL integration tests using a non-owner runtime role in the
  next security test increment. SQLite cannot validate PostgreSQL RLS.
- The current policy set must be reviewed alongside future schema changes.
