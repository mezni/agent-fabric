# Authorization Service

## Purpose

The Authorization Service is the central policy evaluation component of Agent Fabric IAM.

It determines whether an authenticated principal can perform a requested operation within a specific authorization scope.

## Responsibilities

- Evaluate permissions for users and service identities.
- Resolve role assignments.
- Retrieve assigned roles.
- Validate role and assignment scope compatibility.
- Enforce tenant isolation.
- Apply deny-by-default behavior.
- Return an explicit authorization decision.

## Authorization inputs

| Input | Description |
|---|---|
| Principal | Authenticated user or service identity |
| Permission | Permission code, e.g. `agent.create` |
| Scope type | PLATFORM or TENANT |
| Scope ID | Tenant UUID when scope is TENANT |

## Authorization rules

1. A principal must have an applicable role assignment.
2. The assignment must belong to the authenticated principal.
3. The assignment scope must match the requested scope.
4. The role must exist.
5. The role scope must match the assignment scope.
6. The role must contain the requested permission.
7. Otherwise, access is denied.

## Scope isolation

Platform assignments authorize platform operations only.

Tenant assignments authorize operations within their assigned tenant only.

No implicit platform-to-tenant permission inheritance is supported in this implementation.

## Security properties

- Deny by default.
- No implicit permission inheritance.
- No self-granted permissions through agent definitions.
- No direct infrastructure dependencies in the Core.
- No authorization cache in the initial implementation.
- Authorization decisions are explicit and immutable.

## Authorization decision reasons

| Reason | Meaning |
|---|---|
| `permission_granted` | Permission is granted |
| `no_role_assignment` | Principal has no role assignments |
| `role_not_found` | Assigned role cannot be resolved |
| `scope_mismatch` | No assignment matches the requested scope |
| `permission_not_granted` | Matching roles do not contain the permission |
| `invalid_role_scope` | Role and assignment scopes are inconsistent |

## Future extensions

- PostgreSQL authorization repository.
- FastAPI authorization dependencies.
- Authorization decision audit events.
- Policy caching with explicit invalidation.
- Resource-level authorization.
- Explicit privileged cross-tenant access policies.
- Separation of duties and approval policies.

