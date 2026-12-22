# Agent Fabric — Domain and Data Model

**Document:** Domain and Data Model  
**Project:** Agent Fabric  
**Status:** Initial Baseline  
**Version:** 1.0

---

## 1. Purpose

This document defines the initial domain model and logical data model for Agent Fabric.

It establishes:

- Core business entities.
- Entity responsibilities and relationships.
- Entity ownership and lifecycle.
- Multi-client data isolation.
- Execution and approval data structures.
- Persistence requirements.
- Initial PostgreSQL design direction.

This model is an implementation baseline. Physical database details may evolve during implementation without violating the defined domain invariants.

## 2. Domain Design Principles

The domain model follows these principles:

1. **Explicit ownership:** every entity has a clearly defined owner and scope.
2. **Tenant isolation:** client-scoped data must never be accessible across unauthorized client boundaries.
3. **Identity separation:** human users, agents and technical identities are distinct concepts.
4. **Immutable versions:** published agent and workflow versions cannot be modified.
5. **Controlled execution:** execution is a first-class domain concept.
6. **Independent authorization:** permissions and approval decisions are separate.
7. **Auditability:** security-sensitive business operations must generate auditable records.
8. **Traceability:** executions must retain references to the versions and configuration used.
9. **Explicit lifecycle:** important entities have controlled states and transitions.
10. **Persistence independence:** domain logic should not depend directly on PostgreSQL implementation details.

## 3. Domain Contexts

The initial domain is organized into the following bounded contexts.

| Bounded Context | Responsibility |
|---|---|
| Identity and Access | Users, roles, permissions and identities |
| Organization | Clients, teams and organizational scope |
| Agent Management | Agent definitions, versions and releases |
| Workflow Management | Workflow definitions and versions |
| Tool Management | Tool registry and connector references |
| Authorization | Policies and authorization decisions |
| Execution Management | Execution lifecycle and execution steps |
| Approval Management | Approval requests and decisions |
| Observability | Execution trace references and usage |
| Audit | Security-sensitive event records |
| FinOps | Usage metering and cost attribution |

These are logical boundaries. The initial implementation may use a modular monolith while preserving these boundaries.

## 4. Core Domain Entities

### 4.1 Organization Context

#### Client

Represents an organization or customer using Agent Fabric.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| name | String | Client name |
| code | String | Unique client code |
| status | Enum | Active, Suspended, Disabled |
| configuration | JSON | Client configuration reference or settings |
| created_at | Timestamp | Creation timestamp |
| updated_at | Timestamp | Last update timestamp |

A Client is the primary logical isolation boundary.

#### Team

Represents an organizational group within a client.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| client_id | UUID | Owning client |
| name | String | Team name |
| code | String | Team code |
| status | Enum | Active, Disabled |
| created_at | Timestamp | Creation timestamp |
| updated_at | Timestamp | Last update timestamp |

A Team always belongs to one Client.

#### User

Represents a human platform user.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Internal user identifier |
| external_subject | String | Identity provider subject |
| identity_provider | String | Identity provider identifier |
| email | String | User email |
| display_name | String | Display name |
| status | Enum | Active, Disabled |
| created_at | Timestamp | Creation timestamp |

The external identity must be mapped to an internal user record.

#### Membership

Associates a user with a client and optionally one or more teams.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| user_id | UUID | User reference |
| client_id | UUID | Client reference |
| team_id | UUID, nullable | Team reference |
| status | Enum | Active, Suspended |
| created_at | Timestamp | Creation timestamp |

A user may belong to multiple clients and teams, subject to explicit authorization.

#### Role and Permission

A Role groups permissions.

A Permission identifies an allowed action on a resource.

Initial role examples:

- Platform Administrator.
- Agent Administrator.
- Developer.
- Approver.
- Read-only User.

Role assignment is scoped to the relevant platform, client or team context.

Authorization must also evaluate applicable ABAC attributes and policies.

### 4.2 Agent Management Context

#### Agent

Represents the logical identity of an agent.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| client_id | UUID, nullable | Client owner |
| team_id | UUID, nullable | Team owner |
| name | String | Agent name |
| description | Text | Agent purpose |
| scope | Enum | Global, Client, Team |
| status | Enum | Draft, Active, Inactive, Archived |
| created_by | UUID | Creating user |
| created_at | Timestamp | Creation timestamp |
| updated_at | Timestamp | Last update timestamp |

Scope rules:

- Global agents are platform-managed.
- Client agents belong to one client.
- Team agents belong to one team within one client.
- Team administrators cannot independently publish agents.

#### AgentVersion

Represents an immutable version of an agent definition.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| agent_id | UUID | Parent agent |
| version | String | Semantic version |
| definition | JSONB | Declarative agent definition |
| definition_hash | String | Definition integrity hash |
| status | Enum | Draft, Validated, Published, Deprecated |
| created_by | UUID | Author |
| created_at | Timestamp | Creation timestamp |
| published_at | Timestamp, nullable | Publication timestamp |

The definition may include:

- Instructions.
- Capabilities.
- Model preferences.
- Workflow references.
- Required tool references.
- Guardrail configuration references.
- Execution constraints.

The definition must not contain credentials or grant permissions.

#### AgentRelease

Represents the controlled publication and activation of an agent version.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| agent_id | UUID | Agent reference |
| agent_version_id | UUID | Version reference |
| environment | String | DEV, TEST or PROD |
| status | Enum | Pending, Active, RolledBack, Retired |
| published_by | UUID | Publishing administrator |
| published_at | Timestamp | Publication timestamp |

A release references an immutable AgentVersion.

The release lifecycle must be controlled by the publication process.

### 4.3 Workflow Management Context

#### Workflow

Represents a logical workflow.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| client_id | UUID, nullable | Client owner |
| team_id | UUID, nullable | Team owner |
| name | String | Workflow name |
| description | Text | Workflow purpose |
| scope | Enum | Global, Client, Team |
| status | Enum | Draft, Active, Inactive, Archived |
| created_at | Timestamp | Creation timestamp |

#### WorkflowVersion

Represents an immutable workflow definition.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| workflow_id | UUID | Parent workflow |
| version | String | Version |
| definition | JSONB | Workflow structure |
| definition_hash | String | Integrity hash |
| status | Enum | Draft, Validated, Published, Deprecated |
| created_at | Timestamp | Creation timestamp |
| published_at | Timestamp, nullable | Publication timestamp |

A workflow definition describes execution steps, transitions, conditions and references to agents or tools.

### 4.4 Tool Management Context

#### Tool

Represents a registered capability available through Agent Fabric.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| client_id | UUID, nullable | Client owner |
| name | String | Tool name |
| description | Text | Tool purpose |
| category | String | Integration category |
| version | String | Tool version |
| connector_id | UUID | Connector reference |
| input_schema | JSONB | Input contract |
| output_schema | JSONB | Output contract |
| security_classification | String | Risk classification |
| status | Enum | Active, Inactive, Deprecated |
| created_at | Timestamp | Creation timestamp |

#### Connector

Represents an integration adapter to an external system.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| client_id | UUID | Client owner |
| name | String | Connector name |
| connector_type | String | REST, Azure DevOps, GitHub, MCP, etc. |
| version | String | Connector version |
| configuration_ref | String | Reference to externalized configuration |
| secret_ref | String, nullable | Reference to secret provider |
| status | Enum | Active, Inactive, Error |
| created_at | Timestamp | Creation timestamp |

Connector credentials must be stored outside the domain database in an approved secret provider.

#### ToolPermission

Represents an authorization grant for a tool action.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| client_id | UUID | Client scope |
| tool_id | UUID | Tool reference |
| subject_type | Enum | User, Agent, Role, Service |
| subject_id | UUID | Subject reference |
| action | String | Permitted operation |
| effect | Enum | Allow, Deny |
| policy_ref | String, nullable | Policy reference |
| valid_from | Timestamp | Start of validity |
| valid_until | Timestamp, nullable | End of validity |
| created_at | Timestamp | Creation timestamp |

ToolPermission is an authorization configuration record.

It is not an approval record.

The final authorization decision must be evaluated at execution time using the applicable policy context.

### 4.5 Execution Management Context

#### Execution

Represents one agent or workflow execution.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| client_id | UUID | Client context |
| team_id | UUID, nullable | Team context |
| initiated_by | UUID, nullable | Initiating user |
| agent_id | UUID, nullable | Agent reference |
| agent_version_id | UUID, nullable | Executed agent version |
| workflow_id | UUID, nullable | Workflow reference |
| workflow_version_id | UUID, nullable | Executed workflow version |
| status | Enum | Pending, Running, WaitingApproval, Completed, Failed, Cancelled |
| trigger_type | String | User, Event, Schedule, API |
| correlation_id | UUID | Correlation identifier |
| configuration_snapshot_id | UUID, nullable | Execution configuration snapshot |
| started_at | Timestamp, nullable | Start time |
| completed_at | Timestamp, nullable | Completion time |
| created_at | Timestamp | Creation timestamp |

An execution must reference the exact agent and workflow versions used, where applicable.

#### ExecutionStep

Represents an individual step within an execution.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| execution_id | UUID | Parent execution |
| step_key | String | Logical step identifier |
| step_type | String | Agent, Tool, Condition, Approval, etc. |
| status | Enum | Pending, Running, Waiting, Completed, Failed, Skipped |
| input_ref | String, nullable | Secure input reference |
| output_ref | String, nullable | Secure output reference |
| started_at | Timestamp, nullable | Start time |
| completed_at | Timestamp, nullable | Completion time |
| error_code | String, nullable | Error classification |

Large or sensitive execution payloads should not automatically be stored as unrestricted database content.

Use protected references to appropriate storage where necessary.

#### ConfigurationSnapshot

Represents the configuration applied to an execution.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| client_id | UUID | Client scope |
| version | String | Configuration version |
| snapshot | JSONB | Effective configuration |
| snapshot_hash | String | Integrity hash |
| created_at | Timestamp | Creation timestamp |

A running execution retains its configuration snapshot unless an explicitly supported migration applies.

Security authorization must still be re-evaluated before execution.

### 4.6 Authorization Context

#### AuthorizationPolicy

Represents a policy definition.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| client_id | UUID, nullable | Client scope |
| name | String | Policy name |
| policy_type | String | Tool, Agent, Workflow, Data |
| policy_ref | String | Policy engine reference |
| version | String | Policy version |
| status | Enum | Active, Inactive |
| created_at | Timestamp | Creation timestamp |

Policies may be evaluated by an external policy engine such as OPA.

#### AuthorizationDecision

Represents the result of an authorization evaluation.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| execution_id | UUID, nullable | Execution context |
| subject_type | String | User, Agent, Service |
| subject_id | UUID | Subject identifier |
| resource_type | String | Tool, Agent, Data, etc. |
| resource_id | UUID | Resource identifier |
| action | String | Requested action |
| decision | Enum | Allow, Deny |
| policy_version | String, nullable | Evaluated policy version |
| reason_code | String | Decision reason |
| evaluated_at | Timestamp | Evaluation timestamp |

Authorization decisions provide traceability.

A previous Allow decision must not automatically authorize a future operation.

### 4.7 Approval Management Context

#### ApprovalRequest

Represents a request for human authorization of a sensitive action.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| client_id | UUID | Client scope |
| execution_id | UUID | Related execution |
| tool_id | UUID | Target tool |
| requested_by | UUID | Initiating user |
| action | String | Requested operation |
| parameters_hash | String | Hash of exact parameters |
| parameters_ref | String, nullable | Protected parameter reference |
| justification | Text | Business justification |
| status | Enum | Pending, Approved, Rejected, Expired, Cancelled |
| expires_at | Timestamp | Expiration time |
| created_at | Timestamp | Creation timestamp |
| decided_at | Timestamp, nullable | Decision timestamp |

#### ApprovalDecision

Represents an individual approval decision.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| approval_request_id | UUID | Approval request |
| approver_id | UUID | Approver identity |
| decision | Enum | Approved, Rejected |
| comment | Text, nullable | Decision comment |
| decided_at | Timestamp | Decision timestamp |

The model supports recording individual decisions.

Advanced multi-stage and parallel approval policies may be added without changing the fundamental separation between request and decision.

#### ApprovalExecutionBinding

Represents the authorization binding used when executing an approved operation.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| approval_request_id | UUID | Approval request |
| execution_id | UUID | Related execution |
| parameters_hash | String | Approved parameter hash |
| consumed_at | Timestamp, nullable | Consumption time |
| created_at | Timestamp | Creation timestamp |

The execution service must verify that the operation parameters match the approved parameter hash.

Approval consumption must be protected against concurrent reuse and replay.

### 4.8 Audit and Observability Context

#### AuditEvent

Represents an immutable security or administrative audit event.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| client_id | UUID, nullable | Client context |
| actor_type | String | User, Agent, Service |
| actor_id | UUID, nullable | Actor identifier |
| event_type | String | Event classification |
| resource_type | String | Affected resource type |
| resource_id | UUID, nullable | Affected resource |
| execution_id | UUID, nullable | Related execution |
| correlation_id | UUID | Correlation identifier |
| event_data | JSONB | Structured event metadata |
| occurred_at | Timestamp | Event timestamp |

Audit events must be protected against unauthorized modification and deletion.

Where immutable external storage is used, the database record may contain a reference to the protected audit artifact.

#### TraceReference

Represents a reference to distributed tracing data.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| execution_id | UUID | Execution reference |
| trace_id | String | OpenTelemetry trace identifier |
| span_id | String, nullable | Relevant span identifier |
| source | String | Telemetry backend |
| created_at | Timestamp | Creation timestamp |

The trace backend remains responsible for storing full technical traces.

#### UsageRecord

Represents measured or estimated resource consumption.

| Attribute | Type | Description |
|---|---|---|
| id | UUID | Unique identifier |
| client_id | UUID | Client scope |
| team_id | UUID, nullable | Team context |
| user_id | UUID, nullable | User context |
| execution_id | UUID | Execution reference |
| agent_id | UUID, nullable | Agent reference |
| usage_type | String | LLM, Tool, Execution, etc. |
| quantity | Numeric | Measured quantity |
| unit | String | Tokens, calls, seconds, etc. |
| estimated_cost | Numeric, nullable | Estimated cost |
| currency | String, nullable | Currency |
| measurement_type | Enum | Measured, Estimated |
| provider | String, nullable | Provider |
| recorded_at | Timestamp | Measurement timestamp |

Usage records must not claim to measure provider activity that Agent Fabric cannot observe.

## 5. Entity Relationship Diagram

The following diagram represents the initial logical model. It is not a final physical database schema.

```mermaid
erDiagram
    CLIENT ||--o{ TEAM : contains
    USER ||--o{ MEMBERSHIP : has
    CLIENT ||--o{ MEMBERSHIP : grants
    TEAM o|--o{ MEMBERSHIP : associates

    CLIENT o|--o{ AGENT : owns
    TEAM o|--o{ AGENT : scopes
    AGENT ||--o{ AGENT_VERSION : versions
    AGENT ||--o{ AGENT_RELEASE : releases
    AGENT_VERSION ||--o{ AGENT_RELEASE : publishes

    CLIENT o|--o{ WORKFLOW : owns
    TEAM o|--o{ WORKFLOW : scopes
    WORKFLOW ||--o{ WORKFLOW_VERSION : versions

    CLIENT ||--o{ CONNECTOR : configures
    CONNECTOR ||--o{ TOOL : exposes
    CLIENT o|--o{ TOOL : scopes
    TOOL ||--o{ TOOL_PERMISSION : controls

    CLIENT ||--o{ EXECUTION : scopes
    USER o|--o{ EXECUTION : initiates
    AGENT_VERSION o|--o{ EXECUTION : executes
    WORKFLOW_VERSION o|--o{ EXECUTION : executes
    EXECUTION ||--o{ EXECUTION_STEP : contains
    EXECUTION ||--o{ AUTHORIZATION_DECISION : evaluates

    EXECUTION ||--o{ APPROVAL_REQUEST : requires
    TOOL ||--o{ APPROVAL_REQUEST : targets
    APPROVAL_REQUEST ||--o{ APPROVAL_DECISION : receives
    APPROVAL_REQUEST ||--o| APPROVAL_EXECUTION_BINDING : binds

    CLIENT o|--o{ AUDIT_EVENT : scopes
    EXECUTION o|--o{ AUDIT_EVENT : generates
    EXECUTION ||--o{ TRACE_REFERENCE : traces
    EXECUTION ||--o{ USAGE_RECORD : measures
```

## 6. Key Domain Relationships

### 6.1 Organization

- A Client contains multiple Teams.
- A User may have multiple Membership records.
- A Membership associates a User with a Client and optionally a Team.
- Roles and permissions are assigned within an explicit scope.

### 6.2 Agent and Workflow

- An Agent has multiple AgentVersions.
- An AgentRelease references a specific AgentVersion.
- A Workflow has multiple WorkflowVersions.
- Published versions are immutable.
- Executions reference the versions actually used.

### 6.3 Tools and Authorization

- A Connector exposes one or more Tools.
- A Tool may have multiple permission configurations.
- Agent tool requirements are separate from ToolPermission.
- AuthorizationDecision records the result of an actual authorization evaluation.

### 6.4 Execution and Approval

- An Execution contains multiple ExecutionSteps.
- An Execution may generate multiple ApprovalRequests.
- An ApprovalRequest may have multiple ApprovalDecisions.
- An approved action must be bound to its exact parameters.
- An approval does not replace authorization.

### 6.5 Audit and Usage

- An Execution can generate multiple AuditEvents.
- An Execution can reference multiple technical traces.
- An Execution can generate multiple UsageRecords.

## 7. Entity Lifecycle Rules

### 7.1 Agent Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Validated
    Validated --> Published
    Validated --> Draft
    Published --> Deprecated
    Published --> Inactive
    Inactive --> Published
    Deprecated --> [*]
```

A published version is immutable. Modifications require a new version.

### 7.2 Execution Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Running
    Running --> WaitingApproval
    WaitingApproval --> Running
    Running --> Completed
    Running --> Failed
    Pending --> Cancelled
    Running --> Cancelled
    WaitingApproval --> Cancelled
    WaitingApproval --> Failed
```

The execution service must enforce valid state transitions.

### 7.3 Approval Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Approved
    Pending --> Rejected
    Pending --> Expired
    Pending --> Cancelled
    Approved --> [*]
    Rejected --> [*]
    Expired --> [*]
    Cancelled --> [*]
```

Approval decisions are terminal for the corresponding request. A new action or changed parameters require a new approval request.

## 8. Multi-Client Data Isolation

Client isolation is a fundamental domain invariant.

### 8.1 Logical Isolation

For shared deployments:

- Client-owned tables include client_id.
- Queries must apply the authenticated client context.
- Database constraints must prevent invalid cross-client relationships.
- PostgreSQL Row-Level Security may provide an additional enforcement layer.
- Application authorization remains mandatory.

### 8.2 Physical Isolation

For dedicated deployments:

- A client may have a dedicated database or database deployment.
- Client-specific infrastructure and secrets are isolated.
- The same logical domain model is preserved.

### 8.3 Global Resources

Global resources are platform-managed.

Examples:

- Global agent definitions.
- Global policy templates.
- Global tool definitions where applicable.

Global availability does not automatically grant a client permission to execute a resource.

## 9. Initial PostgreSQL Persistence Strategy

PostgreSQL is the transactional persistence foundation for the initial implementation.

Recommended logical table groups:

| Group | Initial Tables |
|---|---|
| Organization | clients, teams, users, memberships |
| IAM | roles, permissions, role_assignments |
| Agents | agents, agent_versions, agent_releases |
| Workflows | workflows, workflow_versions |
| Tools | connectors, tools, tool_permissions |
| Authorization | authorization_policies, authorization_decisions |
| Execution | executions, execution_steps, configuration_snapshots |
| Approval | approval_requests, approval_decisions, approval_execution_bindings |
| Audit | audit_events |
| Observability | trace_references |
| FinOps | usage_records |

### 9.1 Database Conventions

- Use UUID primary keys.
- Use UTC timestamps.
- Use explicit foreign keys.
- Use unique constraints for business identifiers.
- Use JSONB for versioned definitions and flexible structured metadata.
- Use migrations for every schema change.
- Apply indexes based on actual access patterns.
- Use optimistic concurrency or appropriate locking for sensitive state transitions.
- Enforce referential integrity.
- Avoid storing secrets in database records.

### 9.2 Important Constraints

Examples:

- Client code must be unique.
- Agent version must be unique within an agent.
- Workflow version must be unique within a workflow.
- A Team must belong to the same Client as its associated resources.
- A ToolPermission must reference an existing Tool.
- An ApprovalRequest must reference an existing Execution and Tool.
- An ApprovalDecision must reference an existing ApprovalRequest.
- An ApprovalExecutionBinding must match the approved operation.
- A published AgentVersion must not be updated.
- A consumed single-use approval must not be reused.

Composite foreign keys or equivalent database constraints should be used where necessary to enforce tenant consistency.

## 10. Data Security and Retention

The data model must support:

- Client isolation.
- Data classification.
- Restricted access to execution inputs and outputs.
- Secret references rather than secret values.
- Controlled retention.
- Audit integrity.
- Secure deletion where legally permitted.
- Legal hold where required.
- Data export where required.

Execution payloads may contain confidential information. They must not automatically be exposed through logs or audit records.

Retention policies must be defined per data category.

Audit retention must be managed separately from operational trace retention.

## 11. Data Ownership and Responsibility

| Entity Group | Owning Context |
|---|---|
| Client, Team, Membership | Organization |
| User, Role, Permission | Identity and Access |
| Agent, AgentVersion, AgentRelease | Agent Management |
| Workflow, WorkflowVersion | Workflow Management |
| Connector, Tool, ToolPermission | Tool Management |
| AuthorizationPolicy, AuthorizationDecision | Authorization |
| Execution, ExecutionStep | Execution Management |
| ApprovalRequest, ApprovalDecision | Approval Management |
| AuditEvent | Audit |
| TraceReference | Observability |
| UsageRecord | FinOps |

Each bounded context owns its business rules and state transitions.

Other contexts must access its capabilities through defined interfaces rather than directly modifying its data.

## 12. Implementation Mapping

Suggested initial backend package structure:

```text
backend/
└── src/
    └── agent_fabric/
        ├── identity/
        ├── organization/
        ├── agents/
        ├── workflows/
        ├── tools/
        ├── authorization/
        ├── execution/
        ├── approvals/
        ├── audit/
        ├── observability/
        ├── finops/
        ├── shared/
        └── api/
```

Each module should contain only the layers required by its responsibilities.

A typical module may contain:

```text
agents/
├── domain/
├── application/
├── infrastructure/
└── api/
```

The exact package naming and module boundaries will be confirmed in the engineering guide.

## 13. Open Design Decisions

The following details require validation before or during implementation:

1. Exact global resource inheritance rules.
2. Whether users are represented once globally or provisioned per client.
3. Final RBAC and ABAC assignment schema.
4. Exact policy versioning and decision retention.
5. Physical schema for workflow definitions.
6. Execution payload storage and encryption strategy.
7. Audit event storage and immutable evidence mechanism.
8. Approval concurrency and transactional consumption strategy.
9. Exact PostgreSQL RLS implementation.
10. Retention periods and data classification.
11. Whether AgentRelease requires separate deployment records for all environments.
12. Final relationship between agent definitions and workflow definitions.

These decisions must not weaken the security and governance invariants established in the architecture baseline.

## 14. Implementation Acceptance Criteria

The initial domain model is ready for implementation when:

- Core entities and identifiers are defined.
- Client ownership and isolation rules are explicit.
- Agent and workflow versioning are represented.
- Tool requirements are separate from permissions.
- Authorization decisions are represented independently.
- Approval requests and decisions are separate.
- Exact action binding is represented.
- Execution lifecycle and relationships are defined.
- Audit records are separated from technical traces.
- Usage records support measured and estimated values.
- Database constraints can enforce critical invariants.

---

**End of Document**
