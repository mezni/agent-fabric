# Organizational Model

**Project:** Agent Fabric  
**Phase:** P1 — Core Platform & Identity  
**Step:** P1-01 — Organizational Model  
**Status:** Proposed — pending implementation validation

## 1. Purpose

The organizational model defines the structural boundaries used to organize users, clients, environments, and workspaces within Agent Fabric.

It establishes the foundation for:

- Tenant isolation.
- Workspace-level collaboration.
- Environment separation.
- User membership and role assignment.
- Future authentication and authorization.
- Resource ownership and audit attribution.

This model is a foundational domain contract. Authentication and fine-grained authorization will be implemented in subsequent steps.

## 2. Domain Concepts

### 2.1 Client

A Client represents an organization or tenant using Agent Fabric.

Responsibilities:

- Define the tenant boundary.
- Own environments.
- Provide the organizational scope for workspaces.
- Support activation and suspension.

A client is the top-level organizational entity.

### 2.2 Environment

An Environment represents a deployment or operational context belonging to a client.

Supported environment types:

- DEV
- TEST
- PROD

Rules:

- Every environment belongs to exactly one client.
- A client can have at most one environment of each type.
- An environment cannot be associated with another client.
- Environment status controls whether it is active or inactive.

### 2.3 Workspace

A Workspace represents a collaboration and resource-management boundary inside an environment.

Responsibilities:

- Group users and their memberships.
- Provide the organizational scope for projects, agents, workflows, and related resources.
- Establish a boundary for future authorization policies.

Rules:

- Every workspace belongs to one client.
- Every workspace belongs to one environment.
- The environment must belong to the same client as the workspace.
- A workspace slug must be unique within its environment.
- A workspace can be active or archived.

### 2.4 User

A User represents an individual identity in Agent Fabric.

A user is independent of a specific client or workspace.

Responsibilities:

- Represent a human actor.
- Participate in one or more workspaces.
- Act as the identity associated with application operations.

Rules:

- User email addresses are globally unique.
- User status can be ACTIVE or DISABLED.
- A disabled user must not be treated as an active workspace member for authorization purposes.

Authentication credentials and external identity-provider associations are outside the scope of P1-01.

### 2.5 Workspace Membership

A WorkspaceMembership associates a user with a workspace and defines the user's workspace-level role.

Supported roles:

| Role | Intended responsibility |
|---|---|
| OWNER | Workspace ownership and privileged administration |
| ADMIN | Workspace administration |
| ARCHITECT | Architecture design and management |
| DEVELOPER | Development and execution activities |
| VIEWER | Read-only access |

Rules:

- A user can have only one membership per workspace.
- A membership belongs to exactly one workspace and one user.
- A workspace must retain at least one active owner.
- Only an authorized owner can assign or change an OWNER role.
- An administrator cannot remove or demote an owner.
- Membership roles are not global platform permissions.

## 3. Domain Relationships

```mermaid
erDiagram
    CLIENT ||--o{ ENVIRONMENT : owns
    CLIENT ||--o{ WORKSPACE : contains
    ENVIRONMENT ||--o{ WORKSPACE : hosts
    WORKSPACE ||--o{ WORKSPACE_MEMBERSHIP : has
    USER ||--o{ WORKSPACE_MEMBERSHIP : participates

    CLIENT {
        uuid id PK
        string name
        string slug
        string status
    }

    ENVIRONMENT {
        uuid id PK
        uuid client_id FK
        string name
        string type
        string status
    }

    WORKSPACE {
        uuid id PK
        uuid client_id FK
        uuid environment_id FK
        string name
        string slug
        string status
    }

    USER {
        uuid id PK
        string email UK
        string display_name
        string status
    }

    WORKSPACE_MEMBERSHIP {
        uuid id PK
        uuid workspace_id FK
        uuid user_id FK
        string role
    }
```

## 4. Data Integrity Constraints

The database is responsible for enforcing structural integrity, even when application-level validation is bypassed.

### 4.1 Referential Integrity

- Environment references an existing Client.
- Workspace references an existing Client and Environment.
- WorkspaceMembership references an existing Workspace and User.
- Workspace client and environment must belong to the same client.

The workspace-to-environment relationship uses a composite foreign key to prevent cross-client associations.

### 4.2 Uniqueness

| Constraint | Scope |
|---|---|
| Client slug | Global |
| User email | Global |
| Environment type | Per client |
| Workspace slug | Per environment |
| Workspace membership | Per user and workspace |

### 4.3 Lifecycle Constraints

- Suspended clients must not be used for new operational activities.
- Inactive environments must not receive new workspaces or executions.
- Archived workspaces must not accept new operational activities.
- Disabled users must not be granted active access.
- A workspace must always retain at least one active owner.

The application service enforces lifecycle transitions; database constraints enforce structural integrity.

## 5. Application Architecture

The organizational module follows a layered structure.

```text
organization/
├── __init__.py
├── models.py
├── schemas.py
├── repository.py
├── service.py
└── exceptions.py
```

### Models

Responsibilities:

- Define SQLAlchemy entities.
- Define relationships.
- Define database constraints and indexes.
- Represent persisted organizational state.

### Schemas

Responsibilities:

- Validate incoming data.
- Define API input and output contracts.
- Prevent unexpected fields.
- Serialize ORM entities into response objects.

### Repository

Responsibilities:

- Encapsulate database queries.
- Apply resource-scoping filters.
- Provide persistence operations.
- Avoid owning business transactions.

Repositories must not independently commit business operations.

### Service

Responsibilities:

- Implement organizational use cases.
- Enforce business invariants.
- Coordinate repository operations.
- Manage transaction boundaries.
- Convert database integrity errors into domain-level exceptions.

### Exceptions

Responsibilities:

- Define explicit domain errors.
- Distinguish missing resources, duplicate resources, invalid operations, and ownership violations.
- Avoid exposing raw database errors through the API.

## 6. Security Considerations

### 6.1 Tenant Isolation

Every workspace belongs to a client and an environment.

Queries involving workspaces must be scoped to the relevant organizational context.

The client or workspace scope must be derived from a trusted, authenticated execution context in future authentication and authorization layers. It must not be trusted merely because a client identifier was supplied by the frontend.

### 6.2 Authorization

Workspace roles provide the basis for workspace-level authorization.

However:

- Membership is not authentication.
- A role is not a global permission.
- An agent cannot grant itself permissions.
- Future tool execution must verify authorization independently.
- Authorization decisions must be enforced by backend services.

P1-01 defines organizational roles but does not implement the complete RBAC or policy engine.

### 6.3 Identity Lifecycle

A disabled user must not be considered an active participant.

Future authentication must verify that the user exists and is active before issuing an authenticated session.

### 6.4 Auditability

Organizational operations should be auditable, including:

- Client creation and status changes.
- Environment creation and status changes.
- Workspace creation, updates, and archival.
- Membership creation and removal.
- Role assignments and changes.
- Ownership transfers.

Audit event implementation is handled by the platform observability and governance phases.

## 7. Transactional Requirements

The following operations must be atomic:

- Workspace creation and initial owner assignment.
- Membership role changes and ownership validation.
- Membership removal and last-owner validation.

The service layer owns transaction boundaries.

Concurrency-sensitive ownership operations must use database locking or an equivalent concurrency-control mechanism. Application-level checks alone are insufficient to prevent concurrent removal of the last owners.

PostgreSQL integration tests are required to validate the relevant constraints and locking behavior.

## 8. Database and Migration Strategy

- PostgreSQL is the source of truth.
- SQLAlchemy 2.x is used for ORM mapping.
- Alembic manages schema evolution.
- UUIDs identify domain entities.
- Timestamps use timezone-aware values.
- Database constraints enforce referential integrity and uniqueness.
- Production schema changes must be delivered through reviewed migrations.

`Base.metadata.create_all()` is reserved for isolated tests and must not replace production migrations.

## 9. Out of Scope

The following capabilities are intentionally excluded from P1-01:

- Authentication and token issuance.
- External identity-provider integration.
- Global RBAC and permission catalog.
- Policy engine integration.
- API endpoint implementation, unless explicitly included in a later step.
- Project, agent, workflow, and execution domain models.
- Audit event infrastructure.

These capabilities will build on the organizational foundation.

## 10. Validation Checklist

Before considering P1-01 complete, validate:

- [ ] All five entities are implemented.
- [ ] SQLAlchemy relationships initialize successfully.
- [ ] Composite client/environment integrity is enforced.
- [ ] Uniqueness constraints work in PostgreSQL.
- [ ] Workspace creation and initial owner assignment are atomic.
- [ ] Last active owner cannot be removed.
- [ ] Concurrent ownership changes are protected.
- [ ] Role assignment restrictions are enforced.
- [ ] Unit and repository tests pass.
- [ ] PostgreSQL integration tests pass.
- [ ] Alembic migration checks pass.
- [ ] Ruff checks and formatting pass.
- [ ] No production path relies on `create_all()`.

## 11. Completion Criteria

P1-01 is complete when the organizational model is implemented, documented, covered by automated tests, and validated against PostgreSQL.

Until the validation checklist has been executed successfully, the implementation status remains **pending validation**.

## 12. Next Step

**P1-01 Final Review**

Review the organizational model implementation, resolve outstanding integrity and security issues, validate migrations and tests, and confirm readiness before starting P1-02 Authentication.

