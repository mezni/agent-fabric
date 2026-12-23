# Tenant-Aware Authentication Documentation

## Authentication vs Tenant Authorization

### Authentication
- Verifies the identity of the caller (who they are)
- Typically via JWT bearer tokens
- `get_current_principal` extracts the authenticated identity
- Does **not** automatically grant tenant access

### Tenant Authorization
- Determines which tenant(s) the caller can access
- Requires explicit membership validation
- Established via `X-Tenant-ID` header + membership check
- Returns a validated `TenantContext`

## Tenant-Context Establishment Sequence

1. **Principal authentication**: JWT verified, `get_current_principal` extracts `AuthenticatedPrincipal`
2. **Tenant header read**: `X-Tenant-ID` header provided by client
3. **Context establishment**: `TenantContextService.establish()` validates:
   - Principal type must be `user` (not `service`)
   - Tenant exists in database
   - Tenant status is `ACTIVE`
   - User has an `ACTIVE` membership in that tenant
4. **Return validated context**: `TenantContext` value object with `tenant_id`, `principal`, `established_at`

### Failure Mapping

| Condition | HTTP Status | Exception Raised |
|-----------|-------------|------------------|
| Missing bearer token | 401 | Auth credentials missing |
| Invalid bearer token | 401 | JWT validation failed |
| Missing `X-Tenant-ID` header | 422 | `Invalid tenant UUID` (validation error) |
| Invalid tenant UUID format | 422 | FastAPI `HTTPException` |
| Tenant not found | 404 | `TenantNotFoundError` |
| Inactive tenant (suspended/disabled) | 403 | `TenantInactiveError` |
| Missing membership record | 403 | `MembershipNotFoundError` |
| Inactive membership (suspended/revoked) | 403 | `MembershipInactiveError` |
| Wrong principal type (service identity) | 403 | `TenantAccessDeniedError` |

## X-Tenant-ID Semantics

- **Header name**: `X-Tenant-ID`
- **Value**: UUID string representing the target tenant
- **Purpose**: Explicitly identifies which tenant the caller is requesting access to
- **Requirement**: Must be validated against membership - never trust without validation
- **Security**: Prevents tenant selection based on JWT claims alone

## Principal Restrictions

### Authorized Principal Types
- `user`: Regular authenticated users - can establish tenant context via membership

### Rejected Principal Types
- `service`: Service identities - **rejected** from user-membership path
  - Service identity membership model addressed separately (future step)
  - Currently, only user principals can establish tenant context

### Never Do These
- ❌ Obtain tenant identity from JWT claims as substitute for membership validation
- ❌ Allow agent definitions or LLM responses to select authorized tenants
- ❌ Use global mutable variables for current tenant state
- ❌ Use `ContextVar` as authorization source

## Explicit Context Propagation

The `TenantContext` value object must be passed explicitly through application services:

```python
async SomeService:
    def execute(self, tenant_context: TenantContext, ...):
        # Use tenant_context.tenant_id for all tenant-scoped operations
        # Never access tenant identity from hidden state
        pass
```

### Benefits
- **Auditable**: Each service explicitly receives its context
- **Testable**: Context can be mocked/injected in tests
- **Secure**: No hidden tenant state; every decision is visible
- **Reliable**: Revalidate status for long-running jobs before sensitive execution

## Security Rules for Background Workers

1. **Never trust X-Tenant-ID without validating membership** - always check the database
2. **Never obtain tenant identity from JWT claims** as substitute for membership validation
3. **Never allow agent definitions or LLM responses to select an authorized tenant** - always validate explicitly
4. **Never use a global mutable variable for the current tenant** - pass context explicitly
5. **Do not use ContextVar as the authorization source** - explicit context propagation only
6. **Revalidate tenant status for long-running jobs before sensitive execution** - tenant state may change
7. **Pass TenantContext explicitly into tenant-scoped application services** - make authorization auditable

## Database Constraints (from Membership Repository)

- `Unique (tenant_id, user_id)` - prevents duplicate memberships
- `Foreign Key to tenants.id` - ensures tenant exists
- `Foreign Key to iam_users.id` - ensures user exists
- `Index on user_id` - efficient user membership queries
- `Index on (tenant_id, status)` - efficient tenant membership queries with status filter
