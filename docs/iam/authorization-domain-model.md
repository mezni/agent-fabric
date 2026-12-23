# Authorization Domain Model

## 1. Purpose

The Authorization domain defines the platform's Role-Based Access
Control (RBAC) model.

It is responsible for representing:

- Permission catalog entries.
- Roles and their permissions.
- Role assignments to human and service identities.
- Platform-level and tenant-level authorization scopes.

## 2. Permission

A Permission represents a named capability.

Permission codes follow the resource.action convention:

- agent.create
- agent.read
- agent.update
- agent.delete
- workflow.execute
- tool.approve

Permission codes are normalized to lowercase and are immutable.

A permission describes a capability. It does not independently authorize
access to a specific resource.

## 3. Role

A Role is a named collection of permission codes.

A role has:

- Unique identifier.
- Name.
- Description.
- Scope type.
- Permission code collection.

Supported scope types:

- PLATFORM
- TENANT

A role can grant and revoke permissions through domain methods.
Duplicate permission grants have no additional effect.

## 4. Role Assignment

A RoleAssignment grants a role to exactly one principal.

Supported principals:

- User
- ServiceIdentity

A role assignment contains:

- Role identifier.
- Principal identifier.
- Scope type.
- Optional scope identifier.
- Assigning actor identifier.
- Assignment timestamp.

The principal constraint is:

user_id XOR service_identity_id

Exactly one principal must be provided.

## 5. Scope rules

| Role scope | Assignment scope | Scope ID |
|---|---|---|
| PLATFORM | PLATFORM | Must be null |
| TENANT | TENANT | Required |

A role must only be assigned within its declared scope.

Tenant identifiers are represented as UUIDs in this domain model.
The Tenant aggregate will be introduced in the Multi-tenancy phase.

## 6. Security principles

- Deny by default.
- Least privilege.
- Explicit role and permission assignment.
- Platform and tenant scopes must remain distinct.
- Human and service identities use the same role assignment model.
- Agent definitions cannot grant themselves permissions.
- RBAC permission checks do not replace tenant isolation or resource-level
  authorization.
- Tool execution authorization remains enforced by the Tool Execution Gateway.

## 7. Architectural boundaries

This implementation contains pure Python domain objects.

It does not contain:

- SQLAlchemy mappings.
- Database repositories.
- API endpoints.
- Authentication logic.
- Authorization decision services.

Persistence and application-level authorization will be introduced
in subsequent implementation steps.
