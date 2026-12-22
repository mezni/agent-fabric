# BUILD-04 — Core Domain and Database Models

## Delivered
- Client and Team tenant organization entities.
- User, client Membership and TeamMembership entities.
- Role, Permission, RolePermission and RoleAssignment entities.
- UUID primary keys, timestamps, foreign keys, uniqueness and role-scope checks.
- Client repository and client creation service.
- Alembic migration `0002_core_domain`.
- SQLite-backed model/relationship tests.

## Apply
From the repository root, ensure PostgreSQL is running, then:

```bash
cd backend
uv sync --all-groups
uv run alembic upgrade head
uv run alembic current
uv run pytest -v
uv run ruff check .
```

## Tenant isolation notes
`client_id` is explicit on tenant-owned organization and membership records. Team membership is linked through a client membership. The schema does not yet enforce that a TeamMembership's team and membership belong to the same client, nor that a RoleAssignment's role scope matches its membership. Those cross-row invariants must be enforced in the service layer and strengthened with database constraints/triggers or RLS policies in a dedicated security increment. Do not treat this increment as a complete tenant security boundary.

## Git commit
`feat(domain): add core organization identity and authorization models`
