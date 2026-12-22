# BUILD-06 — IAM and Authentication Foundation

## Delivered
- OIDC JWT bearer-token validation using configured issuer, audience, JWKS and RS256.
- Async JWKS retrieval with in-memory cache and unknown-key refresh.
- Entra ID configuration template; no provider-specific login implementation.
- Local user resolution by `(identity_provider, external_subject)`.
- No automatic user provisioning.
- `GET /api/v1/auth/me` for authenticated identity.
- `GET /api/v1/auth/tenant` for authenticated user + verified active client membership.
- Tenant selector is treated as untrusted input and checked against membership under RLS.
- Unique constraint for external identity-provider subjects.

## Configuration
Copy `backend/.env.example` to `backend/.env` and configure:
- `AGENT_FABRIC_OIDC_ENABLED=true`
- `AGENT_FABRIC_OIDC_ISSUER`: exact issuer in the access token `iss` claim.
- `AGENT_FABRIC_OIDC_AUDIENCE`: API audience / application ID URI as configured for the API.
- `AGENT_FABRIC_OIDC_JWKS_URL`: trusted issuer's signing-key endpoint.
- `AGENT_FABRIC_OIDC_IDENTITY_PROVIDER=entra_id`

The user must already exist in `users` with matching `identity_provider` and
`external_subject`, and have an active `memberships` row for the requested client.
Identity provisioning and membership administration are intentionally outside
this authentication increment.

## Migration
```bash
cd backend
uv sync --all-groups
uv run alembic upgrade head
uv run alembic current
```
Expected head: `0004_identity_subject`.

## API usage
Send `Authorization: Bearer <access-token>` to `/api/v1/auth/me`.
For `/api/v1/auth/tenant`, also send `X-Client-ID: <client-uuid>`.
The header selects a tenant to attempt; it does not grant access. The API verifies
active membership inside a transaction-local RLS context before returning it.

## Security boundaries and limitations
- This is a resource-server validation layer, not an interactive login server.
- Frontend must use Authorization Code + PKCE and request an access token for
  the Agent Fabric API; do not send an ID token as an API bearer token.
- Configure exact issuer, audience and JWKS URL from the tenant's trusted OIDC
  metadata. Never accept issuer/JWKS values from request data or token headers.
- Current implementation supports RS256/RSA signing keys only.
- The `users` table is global; tenant-owned membership lookup is protected by RLS.
- RLS is effective only when the runtime DB role is non-superuser and lacks
  BYPASSRLS. Use separate migration and runtime roles.
- Do not expose raw claims, bearer tokens, or signing keys in logs.
- Add PostgreSQL integration tests using the non-owner runtime role before
  production. Unit tests do not prove database RLS behavior.
- Role/permission authorization is not yet implemented here; authentication
  and membership are not equivalent to permission to perform an operation.
