# Agent Fabric — Code Review (2026-12-22)

**Date:** 2026-12-22  
**Reviewer:** AI code review (OpenCode / Big Pickle)  
**Scope:** Repository state on `master` (latest commit reviewed: `85a1e94 feat(security): add tenant-scoped RBAC and ABAC authorization`)  
**Areas reviewed:** backend (FastAPI, config, DB/session, OIDC auth, tenant context, domain models), Alembic migrations, tests, frontend (React/Vite), Docker/env/config, and build/readme docs.

---

## 1. Executive summary

The codebase has a solid early foundation: clear backend package structure, FastAPI app factory/lifespan, Pydantic settings, SQLAlchemy async session setup, domain models for identity/tenancy/RBAC tables, OIDC JWT verification baseline, and PostgreSQL RLS migrations.

However, there are several trust-critical and quality issues that should be addressed before building further:

1. **Tenant isolation context is not transaction-safe** (RLS context set with transaction-local `set_config` but sessions/queries are not explicitly transaction-scoped).
2. **Frontend is currently broken against backend contract** (health endpoint path mismatch) and **frontend typecheck fails**.
3. **Build/test hygiene is failing** (1 failing test, 87 Ruff issues, tracked `__pycache__`/pytest artifacts).
4. **Documentation drifts from implementation** (missing referenced files/migrations; BUILD-07 authorization components are documented but not present in code).

**Net assessment:** promising baseline, but fix the isolation/contract/hygiene issues before adding features.

---

## 2. Validation performed

Commands executed during review:

```bash
cd backend && uv run pytest -q
cd backend && uv run ruff check .
cd frontend && npm run -s typecheck
```

### Results

- **Pytest:** `12 passed, 1 failed, 2 warnings`
  - Failure: `tests/test_health.py::test_readiness_endpoint_returns_ready_after_startup`
  - Cause: test expects old readiness payload `{"status":"ready","application":"Agent Fabric API"}` but endpoint now returns `{"status":"ready","application":"Agent Fabric API","database":"connected"}`.
  - Warnings: Starlette testclient/httpx deprecation warning; deprecated `HTTP_422_UNPROCESSABLE_ENTITY` constant usage.

- **Ruff:** `87 errors` (20 auto-fixable reported)
  - Mostly import ordering/formatting (`I001`, `UP*`, etc.).
  - Includes at least one real unused import: `uuid4` in `backend/tests/test_domain_models.py`.

- **Frontend typecheck:** fails with 1 error
  - `frontend/src/App.tsx`: `Property 'env' does not exist on type 'ImportMeta'` (missing Vite env typing).

---

## 3. Findings and recommendations (prioritized)

## P0 — Critical

### P0.1 Tracked build/cache artifacts in Git

**Evidence**
- Tracked files include bytecode/cache artifacts:
  - `backend/src/agent_fabric/__pycache__/*.pyc`
  - `backend/migrations/**/__pycache__/*.pyc`
  - `backend/tests/__pycache__/*.pyc`
  - `.pytest_cache`/backend pytest cache directories are present in repo workspace
- `.gitignore` already ignores `__pycache__/` and `.pytest_cache/`, but artifacts are already tracked.

**Risk**
- Noisy diffs and merge conflicts.
- Stale/generated files reviewed as source.
- Cross-platform/Python-version churn.

**Recommended fix**
- Remove tracked artifacts from Git index (keep local files if needed):
  - `git rm -r --cached backend/src/agent_fabric/__pycache__ backend/migrations/__pycache__ backend/tests/__pycache__ backend/.pytest_cache .pytest_cache`
- Ensure ignore coverage remains for `__pycache__/`, `*.py[cod]`, `.pytest_cache/`.
- Add CI guard to fail when tracked cache artifacts exist.

---

## P1 — High

### P1.1 RLS tenant context is not transaction-safe (security-critical)

**Evidence**
- `backend/src/agent_fabric/db/session.py:get_db_session()` yields an `AsyncSession` without opening an explicit transaction.
- `backend/src/agent_fabric/security/tenant_context.py:set_tenant_context()` sets tenant via:
  - `SELECT set_config('app.current_client_id', :value, true)` (transaction-local / `is_local=true`).
- `backend/src/agent_fabric/api/auth_dependencies.py:get_current_tenant_principal()` calls `set_tenant_context(...)` then performs membership lookup.

**Risk**
- Tenant context may not be guaranteed to apply to the intended query transaction boundary.
- Behavior may differ by driver/session autocommit settings.
- This can weaken or invalidate the intended PostgreSQL RLS enforcement model.

**Recommended fix**
- Make tenant-scoped access explicitly transactional.
  - Option A (simple): in `get_db_session()`, open a transaction for request scope (`async with session.begin(): yield session`).
  - Option B (clearer): separate read-only non-tenant sessions from tenant-scoped sessions; provide a dependency that begins a transaction and sets tenant context before any tenant-protected query.
- Consider `RESET`/clearing context on exit when reusing connections.
- Add PostgreSQL integration tests (real Postgres) using a **non-owner runtime role** with `NO BYPASSRLS` to prove:
  - no context => no tenant rows visible/writable (fail closed)
  - wrong tenant context => no cross-tenant access
  - correct context + membership => allowed access

**Notes**
- Unit tests for `set_tenant_context()` only verify the SQL call shape; they do not prove RLS effectiveness.

### P1.2 Authentication/tenant resolution hardening gaps

**Evidence**
- `get_current_principal()` validates bearer token via OIDC and resolves local user by `(identity_provider, external_subject)`; returns 403 when not provisioned.
- `get_current_tenant_principal()` takes `X-Client-ID` header (UUID), sets tenant context, then checks active membership for the user.
- No check for `Client.status` (client table has status) during tenant resolution.
- No explicit handling for missing/invalid `X-Client-ID` beyond FastAPI validation (422).

**Risks / gaps**
- Tenant selector validation errors leak as generic validation responses (422) rather than consistent auth/authz envelope.
- An inactive client record is not explicitly blocked in this path.
- No audit trail for authentication/authorization decisions (success/failure) with correlation IDs.
- No auth endpoint rate limiting / abuse protections yet (acceptable for early build, but must be tracked).

**Recommended fix**
- Validate `X-Client-ID` explicitly and return controlled error responses (400/403 as appropriate by policy).
- When resolving tenant membership, also verify client is active (join `Client` or repository method).
- Add structured security/audit logging (no tokens, no raw claims, no secrets) including request/correlation ID.
- Expand tests for:
  - missing/invalid bearer
  - unknown `kid` / bad signature / bad issuer / bad audience / expired token
  - unprovisioned user
  - missing/invalid `X-Client-ID`
  - inactive membership
  - inactive client
  - membership in different tenant

### P1.3 Frontend/backend contract break (health endpoint) + TS build failure

**Evidence**
- Frontend (`frontend/src/App.tsx`) calls `fetch(`${API_URL}/health`)` with default `/api/v1`.
- Backend exposes `GET /api/v1/health/live` and `GET /api/v1/health/ready` (`backend/src/agent_fabric/api/routes/health.py`).
- Frontend typecheck fails: `Property 'env' does not exist on type 'ImportMeta'`.

**Risk**
- UI health indicator will report backend unavailable even when backend is up.
- Frontend typecheck/build pipeline is broken.

**Recommended fix**
- Update frontend to call `/api/v1/health/ready` (or expose a compatibility `/health` endpoint).
- Add Vite typing file (e.g. `frontend/src/vite-env.d.ts`) with:
  - `/// <reference types="vite/client" />`
  - typed `ImportMetaEnv` for `VITE_API_BASE_URL`
- Align UI/backend contract and update tests/docs.
- Add a small smoke/e2e check (Playwright later) for the landing page health status.

### P1.4 Documentation/build-plan drift (including security claims)

**Evidence**
- Root README says "Copy `.env.example` to `.env`..." but root `.env.example` does not exist (only `backend/.env.example` exists).
- `README_BUILD_07.md` references files/paths that do not exist:
  - `backend/src/agent_fabric/authorization/*`
  - `backend/src/agent_fabric/api/authorization_dependencies.py`
  - `backend/tests/authorization`
- `README_BUILD_07.md` claims RBAC/ABAC authorization service and dependency factory were added, but no such modules are present under `backend/src/agent_fabric/`.
- Migration names referenced in docs do not match actual migration files:
  - Actual: `0001_database_foundation.py`, `0002_core_domain.py`, `0003_tenant_row_level_security.py`, `0004_identity_provider_subject.py`
  - Docs mention: `0004_create_identity_authorization.py`, `0005_apply_rls_policies.py`, `0006_add_external_identity.py` (and/or similar mismatched names).

**Risk**
- Onboarding and operations errors.
- False confidence about implemented security controls (especially authorization).
- Harder debugging/auditing of schema state.

**Recommended fix**
- Update READMEs/build notes to reflect actual repository state and migration IDs.
- Either:
  - implement the missing BUILD-07 authorization components + tests, **or**
  - clearly mark BUILD-07 as planned/not yet implemented and remove/qualify "delivered" claims.
- Add a "Current implementation status" section/document mapping BUILD increments to actual code.

---

## P2 — Medium

### P2.1 Configuration and runtime consistency issues

**Evidence / observations**
- `Settings.cors_origins` exists but CORS middleware is not configured in `backend/src/agent_fabric/main.py`.
- `Settings.app_version` defaults to `0.2.0` while package version is `0.4.0` (`backend/pyproject.toml`).
- `backend/alembic.ini` contains a hardcoded DB URL with credentials (env.py overrides at runtime, but static config is confusing/risky).
- `docker-compose.yml` currently provisions Postgres only (not full app stack), while docs/roadmap mention broader local stack.

**Recommended fix**
- Add CORS middleware wiring (conditionally from settings) for frontend/dev usage.
- Single-source app version (e.g. `importlib.metadata.version(...)` fallback to constant) or keep values synchronized.
- Remove/neutralize credentialed default URL in `alembic.ini` and document env-driven migration config.
- Provide a root `.env.example` (or update docs) with consistent variables for compose + backend.
- Define separate DB roles:
  - migration/owner role
  - runtime app role (`NO SUPERUSER`, `NO BYPASSRLS`) for RLS enforcement

### P2.2 DB session lifecycle and API contract polish

**Evidence / observations**
- `get_db_session()` yields a session with no explicit commit/rollback policy (acceptable for read-only now, risky once writes are added).
- Readiness endpoint performs DB connectivity check (`SELECT 1`) which is good, but the contract changed without test/doc alignment.
- Deprecated status constant warning: `HTTP_422_UNPROCESSABLE_ENTITY` in error handler.

**Recommended fix**
- Standardize session lifecycle (transaction scope, rollback on exception, explicit commit boundary for write operations/UoW pattern).
- Update health tests to match the agreed readiness contract (or version the contract explicitly).
- Replace deprecated 422 constant with the current Starlette/FastAPI-compatible constant.

### P2.3 Test and lint baseline is not green

**Evidence**
- Pytest failure due contract drift (see section 2).
- Ruff reports 87 issues (many auto-fixable).

**Recommended fix**
- Fix the failing readiness test (or endpoint contract) immediately.
- Apply `ruff check . --fix` for safe import/order fixes, then manually resolve remaining issues.
- Add CI gates: lint + tests + typecheck (backend/frontend) on PRs.

### P2.4 Domain/model and migration design notes (for next increments)

**Observations (not immediate bugs)**
- Domain models use UUID PKs and timestamp mixins consistently (good).
- Tenant-owned tables have RLS migrations; this is a strong direction.
- `users` is global (by design) while memberships are tenant-scoped; this is reasonable but needs careful query patterns.
- `roles.scope` supports `platform/client/team`, but BUILD-07 notes indicate platform assignment model is not fully implemented (and code for authorization is currently missing).

**Recommended fix / next steps**
- Add repository/service layer patterns that make tenant scoping explicit and hard to bypass.
- Add PostgreSQL migration tests (upgrade/downgrade smoke, constraint validation, RLS behavior).
- Before implementing authorization enforcement, define:
  - permission naming convention
  - policy evaluation order (deny-by-default)
  - ABAC resource attribute loading rules (DB-sourced, never trusted from request payload)

---

## 4. Security-focused review notes

### What is good already
- OIDC verifier enforces configured issuer/audience/algorithm and requires `exp`, `iat`, `sub`.
- JWKS fetch/caching is implemented with async lock and unknown-`kid` refresh.
- Bearer token is not logged in the reviewed code paths.
- No auto-provisioning of identities (explicit 403 for unprovisioned users).
- RLS migrations exist for tenant-owned tables and include `FORCE ROW LEVEL SECURITY`.

### What must be validated before production claims
- RLS effectiveness under the **actual runtime DB role** (non-superuser, no BYPASSRLS).
- Transaction-scoped tenant context handling in real request flows.
- Authorization enforcement (RBAC/ABAC) is **not present in code** despite BUILD-07 README claim.
- Audit logging/persistence for security decisions (authn/authz) is not implemented.
- No rate limiting / abuse controls on auth endpoints yet.

---

## 5. Suggested remediation plan (pragmatic order)

1. **Repo hygiene + green baseline**
   - Remove tracked `__pycache__` / pytest cache artifacts.
   - Fix failing readiness test and Ruff issues.
   - Fix frontend Vite env typing.

2. **Restore working demo contract**
   - Fix frontend health endpoint path (`/health/ready`) or add backend compatibility route.
   - Confirm local startup flow (`backend`, `frontend`, Postgres).

3. **Correct docs to match reality**
   - Update README / BUILD-06 / BUILD-07 to actual files and migration IDs.
   - Mark unimplemented BUILD-07 authorization as planned (or implement it now).

4. **Harden tenant isolation (security-critical)**
   - Make DB session + tenant context transaction-safe.
   - Add Postgres RLS integration tests with runtime role.

5. **Implement/finish authorization increment (if intended now)**
   - Add `authorization` service/policy module and FastAPI dependency.
   - Add deny-by-default RBAC/ABAC tests.
   - Document limitations (platform role assignment, audit persistence, OPA integration).

6. **Operational hardening**
   - CORS config wiring.
   - version/config cleanup.
   - DB role separation (migration vs runtime).
   - CI checks (lint, tests, typecheck).

---

## 6. Proposed immediate fixes (low-risk)

These are small, safe changes that can be done first:

- Update `backend/tests/test_health.py` to expect the `database` field in readiness response.
- Add `frontend/src/vite-env.d.ts` for Vite `import.meta.env` typing.
- Change frontend health fetch to `/api/v1/health/ready`.
- Run `uv run ruff check . --fix` in `backend/` and manually clean remaining lint issues.
- Remove tracked `__pycache__` files from git index and commit hygiene fix.
- Update README/BUILD docs to remove path/migration mismatches.

---

## 7. Review conclusion

The project is moving in the right direction architecturally (clear module boundaries, OIDC baseline, RLS-aware schema). The main blockers to safe continuation are **RLS transaction-boundary correctness**, **broken frontend contract/typecheck**, **non-green quality baseline**, and **documentation claiming missing authorization components**. Addressing those items will create a trustworthy base for BUILD-08+ feature work.