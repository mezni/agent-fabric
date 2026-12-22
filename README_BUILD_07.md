# BUILD-07 — Authorization and Policy Enforcement

## Scope
Adds a deny-by-default authorization service compatible with the existing BUILD-01..06
SQLAlchemy domain and tenant principal. It evaluates tenant-scoped RBAC assignments
and enforces resource/client and team-context ABAC guards. A FastAPI dependency factory
is provided for endpoint enforcement.

## Existing schema reused
BUILD-02 already created `roles`, `permissions`, `role_permissions`, and
`role_assignments`; no duplicate schema migration is introduced.

## Important limitations / next hardening
- Current `role_assignments` are membership-bound. Platform-scoped role assignment
  is therefore not implemented by this increment; it needs a separate platform
  identity assignment model and explicit governance.
- The service intentionally does not treat a client/team request header as proof
  of authorization. It consumes the authenticated `TenantPrincipal`.
- ResourceContext must be populated from a database-loaded resource, not request
  payload fields.
- Sensitive actions such as `agent.publish`, `tool.execute`, and `approval.decide`
  still require their dedicated governance controls (evaluation, Tool Security
  Gateway, HITL and separation of duties). This permission check is necessary,
  not sufficient.
- Authorization audit persistence and a production policy-as-code adapter (OPA)
  are follow-on work; do not claim this increment has delivered them.
- The existing RLS policies should be integration-tested with the actual
  non-owner runtime database role. The role assignment RLS policy currently
  excludes platform-role grants by design.

## Apply
No migration is required.

```bash
cd backend
uv sync --all-groups
uv run pytest tests/authorization -v
uv run pytest -v
uv run ruff check .
```

## Git
`git add backend/src/agent_fabric/authorization backend/src/agent_fabric/api/authorization_dependencies.py backend/tests/authorization README_BUILD_07.md`
`git commit -m "feat(security): add tenant-scoped RBAC and ABAC authorization"`
