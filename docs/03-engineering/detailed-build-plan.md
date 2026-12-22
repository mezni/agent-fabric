# Agent Fabric — Detailed Build Plan

**Document:** `docs/03-engineering/detailed-build-plan.md`  
**Status:** Proposed implementation baseline  
**Project:** Agent Fabric  
**Delivery strategy:** Demo → MVP → Industrialization

---

## 1. Purpose

This document defines the detailed implementation plan for Agent Fabric.

It translates the approved architecture, product scope, functional requirements and engineering principles into incremental engineering activities.

The objectives are to:

- Establish a reproducible development environment.
- Build the platform incrementally.
- Preserve architectural boundaries and security invariants.
- Deliver a working end-to-end demonstration early.
- Validate technical assumptions before introducing unnecessary complexity.
- Prepare the platform for a first-client MVP.
- Maintain traceability between requirements, implementation and tests.

Each build increment must produce working, testable software.

## 2. Delivery principles

### 2.1 Incremental implementation

Implementation follows dependency order rather than building every architectural component independently.

The preferred sequence is:

1. Engineering foundation.
2. Core platform and persistence.
3. Identity and tenant context.
4. Agent and workflow management.
5. Governed execution.
6. Tool integration.
7. Human approval.
8. Observability and audit.
9. Frontend administration.
10. First business integration.
11. MVP hardening.

### 2.2 Definition of Done

Every build increment must satisfy the following conditions:

- Implementation follows the agreed architecture.
- Public interfaces and data contracts are defined.
- Input validation is implemented.
- Authorization is enforced where applicable.
- Unit tests cover business logic.
- Integration tests cover relevant infrastructure interactions.
- Error handling is explicit.
- Logs and traces contain correlation identifiers where applicable.
- Database changes use versioned migrations.
- Configuration is environment-driven.
- No secrets are committed.
- Documentation is updated.
- Local environment can be started and tested.
- A Git commit message is provided.

### 2.3 Security invariants

The following rules apply throughout implementation:

1. Deny by default.
2. An agent cannot grant itself permissions.
3. Agent definitions cannot bypass platform authorization.
4. All write operations require human approval.
5. Approval must be bound to the exact action and parameters.
6. Authorization is checked immediately before execution.
7. Tenant isolation is enforced at application and data-access boundaries.
8. Secrets never appear in agent definitions, logs or LLM prompts.
9. External agents and plugins are untrusted by default.
10. Security controls must not depend exclusively on LLM behavior.

---

# 3. Build roadmap overview

| Phase | Build range | Main objective |
|---|---|---|
| Phase 0 | BUILD-01 to BUILD-10 | Development and infrastructure foundation |
| Phase 1 | BUILD-11 to BUILD-20 | Core platform services |
| Phase 2 | BUILD-21 to BUILD-30 | Governed agent execution |
| Phase 3 | BUILD-31 to BUILD-40 | Integrations and first business scenario |
| Phase 4 | BUILD-41 to BUILD-50 | Frontend and administration |
| Phase 5 | BUILD-51 to BUILD-60 | MVP security, reliability and operations |
| Phase 6 | BUILD-61 onward | Industrialization and advanced capabilities |

The build identifiers are planning identifiers. They do not imply that every item must become a separate deployment or microservice.

---

# 4. Phase 0 — Engineering and Infrastructure Foundation

**Objective:** Establish a reproducible local development environment.

### BUILD-01 — Repository and Development Foundation

Scope:

- Create the Agent Fabric repository structure.
- Establish frontend and backend projects.
- Configure Python with `uv`.
- Configure React, TypeScript and Vite.
- Establish development conventions.
- Add initial README and environment templates.
- Configure formatting, linting and test commands.

Expected structure:

```text
agent-fabric/
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.ts
├── backend/
│   ├── src/
│   │   └── agent_fabric/
│   ├── tests/
│   └── pyproject.toml
├── database/
│   ├── migrations/
│   └── seeds/
├── infrastructure/
│   └── docker/
├── docs/
├── scripts/
├── tests/
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

Acceptance criteria:

- Frontend starts locally.
- Backend starts locally.
- Python dependencies are managed through `uv`.
- Initial tests execute successfully.
- No secrets are committed.

### BUILD-02 — FastAPI Application Foundation

Scope:

- Create FastAPI application entry point.
- Establish API versioning.
- Add configuration management using Pydantic Settings.
- Add dependency injection conventions.
- Add standardized error responses.
- Add health and readiness endpoints.
- Separate API routes from application and domain logic.

Acceptance criteria:

- API starts successfully.
- `/health/live` and `/health/ready` respond correctly.
- Configuration validation works.
- API tests execute independently.

### BUILD-03 — React Frontend Foundation

Scope:

- Configure React and TypeScript.
- Establish application routing.
- Define application layout.
- Create reusable UI components.
- Establish API client conventions.
- Add loading, empty and error states.
- Prepare authentication integration boundaries.

Acceptance criteria:

- Application loads in the browser.
- Navigation works.
- API connectivity is established.
- UI follows a consistent design system.

### BUILD-04 — PostgreSQL and Persistence Foundation

Scope:

- Configure PostgreSQL.
- Configure SQLAlchemy 2.x.
- Configure psycopg 3.
- Configure Alembic.
- Establish database session management.
- Define transaction conventions.
- Add initial database migration.
- Configure local persistent storage.

Acceptance criteria:

- Backend connects to PostgreSQL.
- Migrations execute successfully.
- Database connection failures are handled.
- Persistence tests pass.

### BUILD-05 — RabbitMQ and Messaging Foundation

Scope:

- Configure RabbitMQ.
- Define event envelope.
- Define message identifiers and correlation identifiers.
- Establish producer and consumer abstractions.
- Implement retry and dead-letter conventions.
- Establish idempotent message-processing conventions.

Acceptance criteria:

- Application can publish and consume a test event.
- Failed messages follow the defined retry policy.
- Message correlation is preserved.
- Business event messaging is distinct from background task execution.

### BUILD-06 — Object Storage Foundation

Scope:

- Configure local object storage using RustFS.
- Establish storage abstraction.
- Define bucket and object naming conventions.
- Implement upload and download operations.
- Establish metadata and access-control conventions.
- Prepare the abstraction for Azure Blob Storage.

Acceptance criteria:

- Application can store and retrieve an object.
- Object metadata is persisted.
- Storage configuration is environment-driven.

### BUILD-07 — Docker Compose Environment

Scope:

- Integrate backend, frontend and infrastructure services.
- Configure service dependencies and health checks.
- Configure persistent volumes.
- Configure local networking.
- Establish environment variables.
- Define service startup and shutdown behavior.

Acceptance criteria:

- The local stack starts using Docker Compose.
- Services become healthy.
- Data persists after container restart.
- No credentials are hardcoded in source code.

### BUILD-08 — Logging and Health Monitoring

Scope:

- Establish structured application logging.
- Introduce correlation identifiers.
- Add health checks for infrastructure dependencies.
- Define error logging conventions.
- Prepare OpenTelemetry integration.

Acceptance criteria:

- Requests can be correlated through logs.
- Infrastructure failures are observable.
- Sensitive information is excluded from logs.

### BUILD-09 — Development Scripts and Tooling

Scope:

- Add scripts for starting and stopping the environment.
- Add migration commands.
- Add test commands.
- Add formatting and linting commands.
- Add database reset and seed commands.
- Document developer workflows.

Acceptance criteria:

- Developers can execute common tasks consistently.
- Commands are documented.
- Python operations use `uv`.

### BUILD-10 — Foundation Validation

Scope:

- Execute backend tests.
- Execute frontend tests.
- Validate migrations.
- Validate service health.
- Validate Docker Compose startup.
- Validate configuration handling.
- Add initial CI pipeline.

Acceptance criteria:

- Clean checkout can reproduce the development environment.
- CI executes baseline checks.
- All foundation tests pass.

**Phase 0 exit gate:** A developer can clone Agent Fabric, start the local environment, execute tests and access the frontend and backend.

---

# 5. Phase 1 — Core Platform Services

**Objective:** Establish the domain, identity, tenant and configuration foundations.

### BUILD-11 — Core Domain and Shared Contracts

Scope:

- Implement shared identifiers and value objects.
- Define API schemas.
- Define domain exceptions.
- Define pagination and filtering contracts.
- Establish module boundaries.
- Implement common audit metadata.

Acceptance criteria:

- Contracts are independently testable.
- Domain logic does not depend on infrastructure implementations.
- API schemas are documented.

### BUILD-12 — Tenant and Client Management

Scope:

- Implement Client entity and lifecycle.
- Implement Team entity and lifecycle.
- Establish tenant context.
- Implement tenant-scoped repositories.
- Add database tenant isolation controls.
- Prepare PostgreSQL Row-Level Security where applicable.

Acceptance criteria:

- Client data is isolated.
- Cross-client access is denied.
- Tenant context is mandatory for tenant-scoped operations.

### BUILD-13 — Identity and Authentication

Scope:

- Integrate OIDC/OAuth2.
- Prepare Microsoft Entra ID integration.
- Validate identity tokens.
- Establish user identity context.
- Implement user lifecycle.
- Separate user, agent and technical identities.

Acceptance criteria:

- Authenticated users can access protected endpoints.
- Invalid tokens are rejected.
- User identity is propagated to application services.

### BUILD-14 — Authorization and Policy Engine

Scope:

- Implement RBAC.
- Implement ABAC context.
- Define policy evaluation contracts.
- Introduce Policy Decision Point and Policy Enforcement Point.
- Prepare OPA integration.
- Implement deny-by-default behavior.

Acceptance criteria:

- Authorization is enforced server-side.
- Unauthorized operations are rejected.
- Decisions contain policy and correlation references.
- Agent declarations cannot create permissions.

### BUILD-15 — Configuration Management

Scope:

- Implement platform, client and team configuration.
- Establish controlled inheritance.
- Validate configuration schemas.
- Implement versioned configuration snapshots.
- Define configuration activation rules.

Acceptance criteria:

- Configuration precedence is deterministic.
- Team configuration cannot weaken client security.
- Each execution can reference its configuration version.

### BUILD-16 — Secret Management Abstraction

Scope:

- Define SecretProvider contract.
- Implement local development secret provider.
- Prepare Azure Key Vault provider.
- Define secret references in configuration.
- Establish secret rotation conventions.

Acceptance criteria:

- Secrets are never stored in YAML definitions.
- Secrets are not returned through APIs.
- Secret access is controlled and auditable.

### BUILD-17 — Agent Registry

Scope:

- Implement Agent and AgentVersion entities.
- Support declarative agent definitions.
- Add YAML parsing and schema validation.
- Implement agent lifecycle.
- Support Global, Client and Team scopes.
- Implement controlled catalog inheritance.

Acceptance criteria:

- Invalid definitions cannot be registered.
- Agent versions are immutable.
- Scope restrictions are enforced.

### BUILD-18 — Workflow Registry

Scope:

- Implement Workflow and WorkflowVersion entities.
- Define workflow YAML schema.
- Validate agent references.
- Validate workflow dependencies.
- Define execution limits and timeouts.

Acceptance criteria:

- Valid workflows can be registered.
- Invalid references are rejected.
- Workflow versions are immutable.

### BUILD-19 — Agent Release Management

Scope:

- Implement release artifacts.
- Define semantic versioning.
- Implement release lifecycle.
- Prepare DEV → TEST → PROD promotion.
- Establish compatibility checks.
- Define rollback behavior.

Acceptance criteria:

- Published versions cannot be silently modified.
- Release history is available.
- Promotion requires the appropriate validation gates.

### BUILD-20 — Core Platform Administration APIs

Scope:

- Client management APIs.
- Team management APIs.
- Agent registry APIs.
- Workflow registry APIs.
- Configuration APIs.
- Release management APIs.

Acceptance criteria:

- APIs enforce authentication and authorization.
- API contracts are documented.
- Integration tests cover critical operations.

**Phase 1 exit gate:** Agent Fabric can manage clients, users, policies, agents, workflows and versioned releases.

---

# 6. Phase 2 — Governed Agent Execution

**Objective:** Build the execution runtime with security, resilience and human approval.

### BUILD-21 — Execution Domain and Lifecycle

Scope:

- Implement Execution and ExecutionStep.
- Define execution states.
- Implement execution correlation.
- Establish execution context.
- Define cancellation and timeout semantics.

Acceptance criteria:

- Execution lifecycle is explicit.
- State transitions are validated.
- Every execution has a unique identifier.

### BUILD-22 — Workflow Engine Abstraction

Scope:

- Define WorkflowEngine contract.
- Implement WorkflowRegistry integration.
- Implement ExecutionManager.
- Implement StateStore.
- Define workflow persistence and recovery contracts.

Technology direction:

- LangGraph is an orchestration candidate.
- The platform must retain an engine abstraction.
- The initial implementation must not couple domain services directly to LangGraph.

Acceptance criteria:

- A workflow can execute through the abstraction.
- Execution state can be persisted.
- Engine-specific details do not leak into domain contracts.

### BUILD-23 — Background Execution Workers

Scope:

- Establish worker runtime.
- Implement asynchronous execution dispatch.
- Integrate Celery as the initial task-processing candidate.
- Separate task queues from the business Event Bus.
- Implement retry and timeout behavior.

Acceptance criteria:

- Long-running workflows do not occupy API request workers.
- Failed tasks are observable.
- Duplicate task delivery does not create duplicate business actions.

### BUILD-24 — Agent Runtime

Scope:

- Implement agent execution lifecycle.
- Load approved agent versions.
- Build execution context.
- Apply configuration snapshots.
- Enforce agent-level execution limits.
- Integrate orchestration engine.

Acceptance criteria:

- Only approved versions can execute.
- Execution context is reproducible.
- Agent execution is correlated with its parent workflow.

### BUILD-25 — LLM Gateway

Scope:

- Define provider-independent model contracts.
- Implement model registry.
- Implement deterministic model routing.
- Implement tenant model policies.
- Implement provider adapters.
- Normalize usage information.
- Integrate fake provider for tests.
- Prepare Azure OpenAI and local model adapters.

Acceptance criteria:

- All platform LLM calls pass through the gateway.
- Model access is deny-by-default.
- Tenant policy is enforced.
- Usage is associated with execution.
- Provider-specific details remain behind adapters.

### BUILD-26 — Tool Registry and Execution Gateway

Scope:

- Implement Tool and ToolVersion.
- Define tool manifests and schemas.
- Implement tool registry.
- Implement Tool Security Gateway.
- Implement authorization before execution.
- Validate tool parameters.
- Enforce timeouts and quotas.
- Record execution results.

Critical rule:

An agent can declare that it needs a tool, but it cannot grant itself permission to use that tool.

Acceptance criteria:

- Tool execution requires explicit authorization.
- Tool arguments are validated.
- Unauthorized calls are denied before reaching the connector.
- All calls are auditable.

### BUILD-27 — Human-in-the-Loop Approval

Scope:

- Implement ApprovalRequest and ApprovalDecision.
- Bind approval to exact action parameters.
- Implement approval expiration.
- Implement approver authorization.
- Prevent self-approval.
- Support approval and rejection.
- Resume suspended workflows after decisions.

Acceptance criteria:

- All write operations require approval.
- Modified parameters invalidate the previous approval.
- Expired approvals cannot be executed.
- Approval history is auditable.

### BUILD-28 — Agent Security Runtime and Guardrails

Scope:

- Implement input validation.
- Implement prompt-injection defenses.
- Implement sensitive-data detection.
- Establish output validation.
- Enforce tool allowlists.
- Implement execution limits.
- Establish security event handling.

Acceptance criteria:

- Security controls execute independently of LLM decisions.
- High-risk actions are blocked or require approval.
- Security decisions are traceable.

### BUILD-29 — Execution Resilience

Scope:

- Implement retry policies.
- Implement circuit breakers.
- Implement execution checkpoints.
- Support cancellation.
- Define compensation mechanisms.
- Implement dead-letter handling.
- Define recovery procedures.

Acceptance criteria:

- Recoverable failures do not lose execution state.
- Non-recoverable failures are classified.
- Retries do not bypass authorization or approval.

### BUILD-30 — End-to-End Governed Execution

Scope:

- Execute an approved agent.
- Execute a workflow.
- Invoke an authorized tool.
- Pause for human approval.
- Resume after approval.
- Persist execution state.
- Record audit and trace references.

Acceptance criteria:

- A complete execution can be demonstrated.
- Write operations cannot bypass HITL.
- Execution history is available.

**Phase 2 exit gate:** Agent Fabric can safely execute versioned agents and workflows, invoke authorized tools and suspend/resume execution around human approvals.

---

# 7. Phase 3 — Integrations and First Business Scenario

**Objective:** Connect the platform to a real client-facing use case.

### BUILD-31 — Connector SDK and Registry

Scope:

- Define connector contracts.
- Implement connector registry.
- Define connector manifests.
- Establish connector versioning.
- Enforce connector permissions.
- Define isolated connector execution boundaries.

Acceptance criteria:

- New connectors can be registered without modifying core domain logic.
- Connector permissions are explicit.
- Connector failures are isolated.

### BUILD-32 — Pipeline Monitoring Integration

Scope:

- Implement the first pipeline connector.
- Read pipeline execution status.
- Retrieve failure details.
- Retrieve relevant logs and metadata.
- Normalize pipeline events.

Acceptance criteria:

- Agent Fabric can retrieve pipeline status.
- Failure information is available to diagnostic agents.
- Integration credentials are managed securely.

### BUILD-33 — Pipeline Rerun Action

Scope:

- Implement rerun action contract.
- Validate pipeline identifier and parameters.
- Apply authorization.
- Create approval request.
- Execute rerun only after approval.
- Capture the external execution identifier.

Acceptance criteria:

- Rerun cannot happen without approval.
- Duplicate requests are handled idempotently.
- The result is associated with the originating execution.

### BUILD-34 — MCP Gateway

Scope:

- Expose governed capabilities through MCP.
- Authenticate MCP clients.
- Map MCP requests to platform identities.
- Apply the same authorization and tool policies.
- Record MCP calls.

Acceptance criteria:

- MCP clients can discover permitted tools.
- MCP requests cannot bypass Tool Security Gateway.
- Unauthorized clients cannot invoke tools.

### BUILD-35 — REST Integration APIs

Scope:

- Define external integration API contracts.
- Implement authentication and authorization.
- Add versioning.
- Add idempotency support.
- Add request correlation.

Acceptance criteria:

- External applications can integrate through documented APIs.
- API permissions are enforced.
- Requests are auditable.

### BUILD-36 — Event Integration

Scope:

- Implement inbound event handling.
- Implement outbound event publishing.
- Define event schemas.
- Implement event authentication.
- Add retry and dead-letter policies.
- Add reconciliation support.

Acceptance criteria:

- Events are validated.
- Duplicate events are safely handled.
- Event processing is observable.

### BUILD-37 — Knowledge and Retrieval Foundation

Scope:

- Implement document ingestion.
- Establish metadata and classification.
- Implement PostgreSQL and pgvector initial retrieval.
- Add lexical retrieval.
- Implement authorization filtering.
- Return source citations and provenance.

Acceptance criteria:

- Users only retrieve authorized information.
- Responses contain source references.
- Document metadata is preserved.

### BUILD-38 — Incident Diagnostic Agent

Scope:

- Define diagnostic agent.
- Retrieve pipeline execution information.
- Retrieve relevant logs.
- Identify likely failure causes.
- Produce structured diagnosis.
- Include evidence and confidence indicators.

Acceptance criteria:

- Agent uses approved tools.
- Diagnosis references retrieved evidence.
- Agent does not execute write operations.

### BUILD-39 — Rerun Workflow

Scope:

- Define diagnostic and rerun workflow.
- Integrate diagnostic agent.
- Prepare rerun request.
- Request approval.
- Execute approved rerun.
- Capture final status.

Acceptance criteria:

- End-to-end business scenario works.
- Approval is mandatory.
- Execution history is complete.

### BUILD-40 — Demo Integration Validation

Scope:

- Validate the complete pipeline failure scenario.
- Validate Copilot/MCP interaction.
- Validate approval from the portal.
- Validate trace and cost visibility.
- Document demo setup and recovery.

Acceptance criteria:

- Demo can be repeated reliably.
- All steps are traceable.
- No production write operation is possible without approval.

**Phase 3 exit gate:** The first business scenario is operational with one real integration and a complete governed execution flow.

---

# 8. Phase 4 — Frontend and Administration

**Objective:** Provide the user interfaces required to operate and demonstrate Agent Fabric.

### BUILD-41 — Application Shell and Navigation

- Implement authenticated application layout.
- Implement navigation and role-based visibility.
- Add environment and tenant context.
- Establish reusable page layouts.

### BUILD-42 — Dashboard

- Display platform health.
- Display execution statistics.
- Display pending approvals.
- Display recent activity.
- Display consumption summaries.

### BUILD-43 — Client and Team Administration

- Client list and details.
- Team management.
- User membership management.
- Role assignment.
- Tenant configuration views.

### BUILD-44 — Agent Registry UI

- Agent catalog.
- Search and filtering.
- Agent details.
- Version history.
- Agent definition viewer.
- Registration and validation workflows.

### BUILD-45 — Workflow Management UI

- Workflow catalog.
- Workflow details.
- Version history.
- YAML definition viewer/editor.
- Validation feedback.
- Execution configuration.

### BUILD-46 — Execution Explorer

- Execution list.
- Execution details.
- Step-by-step history.
- Execution status.
- Tool calls.
- Error details.
- Correlation and trace references.

### BUILD-47 — Approval Center

- Pending approvals.
- Approval details.
- Requested action and parameters.
- Approve/reject actions.
- Approval history.
- Expiration information.

### BUILD-48 — Tool and Connector Administration

- Tool catalog.
- Connector catalog.
- Tool schemas.
- Permission configuration.
- Connector status.
- Tool execution history.

### BUILD-49 — Policy Administration

- Policy catalog.
- Policy details.
- Client/team scope.
- Policy validation.
- Authorization decision history.

### BUILD-50 — Observability and FinOps UI

- Execution metrics.
- Agent usage.
- LLM usage.
- Estimated costs.
- Error rates.
- Execution duration.
- Client/team consumption views.

**Phase 4 exit gate:** Administrators and business users can manage and monitor the platform through the web application.

---

# 9. Phase 5 — MVP Hardening and First-Client Readiness

**Objective:** Prepare a secure, supportable and deployable MVP.

### BUILD-51 — Complete Audit Architecture

- Define immutable audit events.
- Separate audit evidence from operational traces.
- Add integrity and retention controls.
- Prepare Azure Blob WORM integration.
- Implement audit export.

### BUILD-52 — OpenTelemetry and AgentOps

- Add distributed tracing.
- Instrument API, workers, tools and LLM calls.
- Add metrics.
- Define execution-level correlation.
- Prepare dashboards and alerts.

### BUILD-53 — Usage Metering and FinOps

- Normalize usage records.
- Calculate estimated LLM costs.
- Implement pricing history.
- Add budgets and quotas.
- Add showback reports.
- Distinguish measured, estimated and billed costs.

Note: GitHub Copilot internal model consumption is not automatically measured by Agent Fabric's LLM Gateway.

### BUILD-54 — Evaluation Platform

- Define evaluation datasets.
- Implement agent evaluation contracts.
- Add quality metrics.
- Add security evaluations.
- Add regression testing.
- Enforce mandatory publication gates.

### BUILD-55 — Release and Environment Promotion

- Define DEV, TEST and PROD environments.
- Implement promotion workflow.
- Validate artifact compatibility.
- Enforce evaluation gates.
- Implement rollback.

### BUILD-56 — Security Validation

- Threat-model review.
- SAST and dependency scanning.
- Container and IaC scanning.
- API and MCP security testing.
- Tenant isolation testing.
- Prompt-injection testing.
- Authorization bypass testing.

### BUILD-57 — Performance and Capacity

- Establish baseline load tests.
- Validate 50 concurrent users.
- Measure platform response excluding LLM time.
- Test worker concurrency.
- Test queue behavior.
- Evaluate database pooling and bottlenecks.

### BUILD-58 — Backup and Disaster Recovery

- Database backup.
- Object storage backup.
- Restore validation.
- Recovery procedures.
- Define and validate RPO/RTO.

### BUILD-59 — Deployment and Operations Kit

- Docker Compose deployment.
- Configuration templates.
- Preflight checks.
- Health and diagnostics commands.
- Backup/restore scripts.
- Upgrade and rollback procedures.
- Operational runbooks.

### BUILD-60 — MVP Acceptance

- Validate functional requirements.
- Validate security invariants.
- Validate end-to-end business scenarios.
- Validate operational procedures.
- Complete user acceptance testing.
- Produce MVP release documentation.

**Phase 5 exit gate:** A first-client installation can be deployed, configured, operated and supported under the agreed security and operational constraints.

---

# 10. Phase 6 — Industrialization

This phase is deliberately progressive. Capabilities are introduced when justified by client needs, operational evidence and business value.

### BUILD-61 — Advanced Multi-Agent Orchestration

- Workflow-driven collaboration.
- Supervisor-driven delegation.
- Delegation policies.
- Shared execution budgets.
- Controlled context sharing.
- Agent interaction tracing.

### BUILD-62 — Advanced Agent Sandbox

- Isolated test environments.
- Synthetic data.
- Mock connectors.
- Simulation engine.
- Versioned test datasets.
- Agent testing CLI.

### BUILD-63 — Advanced Scheduling

- Scheduled execution.
- Event-driven triggers.
- Conditional triggers.
- Execution quotas.
- Missed-trigger recovery.
- Scheduling audit.

### BUILD-64 — Notification Hub

- In-application notifications.
- Microsoft Teams integration.
- Email integration.
- Escalations.
- Notification preferences.
- Delivery history.

Notifications must never be treated as approval decisions.

### BUILD-65 — Advanced Knowledge Management

- Hybrid retrieval.
- Reranking.
- Knowledge freshness.
- Document lineage.
- Advanced access controls.
- Evaluation of retrieval quality.

### BUILD-66 — External Agent Interoperability

- A2A integration.
- External agent registry.
- Agent identity resolution.
- Delegation policies.
- External task tracking.
- Cross-platform audit correlation.

### BUILD-67 — Advanced FinOps and Billing

- Cost allocation.
- Chargeback.
- Pricing catalog.
- Subscription management.
- Billing integration.
- Commercial analytics.

### BUILD-68 — Capacity Management and Autoscaling

- Admission control.
- Priority scheduling.
- Backpressure.
- Worker autoscaling.
- SLO management.
- Capacity forecasting.

### BUILD-69 — Customer Deployment Kit

- Installation CLI.
- Deployment manifests.
- Configuration wizard.
- Automated preflight.
- Deployment validation report.
- Upgrade and migration tooling.

### BUILD-70 — Platform Lifecycle and Federation

- Controlled platform upgrades.
- Compatibility management.
- Federated catalog distribution.
- Release channels.
- Optional Control Plane integration.
- Customer Plane autonomy validation.

**Phase 6 exit gate:** Agent Fabric supports repeatable multi-client deployment, advanced governance, scaling and controlled platform evolution.

---

# 11. Cross-cutting engineering workstreams

These workstreams are not independent build phases. They must be integrated into every relevant increment.

| Workstream | Required activities |
|---|---|
| Security Engineering | Threat modeling, secure coding, authorization tests, vulnerability scanning |
| Architecture Governance | Module boundaries, ADR updates, contract validation |
| Testing | Unit, integration, contract, security, regression and end-to-end tests |
| Observability | Logs, metrics, traces, audit and correlation |
| Data Governance | Classification, retention, access control, lineage and deletion |
| Documentation | API contracts, architecture, runbooks and developer guides |
| CI/CD | Automated validation, build, security checks and release gates |
| FinOps | Usage measurement, cost attribution and budget controls |

---

# 12. Build dependencies

The following dependency relationships are mandatory:

```mermaid
flowchart TD
    A[BUILD-01 Repository Foundation]
    B[BUILD-02 to BUILD-10 Infrastructure]
    C[BUILD-11 to BUILD-20 Core Platform]
    D[BUILD-21 to BUILD-30 Execution Runtime]
    E[BUILD-31 to BUILD-40 Integrations]
    F[BUILD-41 to BUILD-50 Frontend]
    G[BUILD-51 to BUILD-60 MVP Hardening]
    H[BUILD-61 to BUILD-70 Industrialization]

    A --> B
    B --> C
    C --> D
    D --> E
    C --> F
    D --> F
    E --> G
    F --> G
    G --> H
```

Some frontend work can proceed in parallel with backend implementation once the API contracts are stable.

Security, testing and observability are continuous activities, not final phases.

---

# 13. Release milestones

## Milestone M0 — Engineering Foundation

Expected result:

- Reproducible repository.
- Local infrastructure.
- Backend and frontend.
- Database migrations.
- Automated tests.

## Milestone M1 — Core Platform

Expected result:

- Client and team management.
- Identity and authorization.
- Agent and workflow registries.
- Versioned configuration and releases.

## Milestone M2 — Governed Runtime

Expected result:

- Agent execution.
- Workflow orchestration.
- LLM Gateway.
- Tool Security Gateway.
- HITL approval.
- Execution persistence.

## Milestone M3 — Working Demonstration

Expected result:

- Pipeline monitoring integration.
- Diagnostic agent.
- Governed rerun workflow.
- Approval portal.
- Trace and cost visibility.

## Milestone M4 — First-Client MVP

Expected result:

- Administrative frontend.
- Production-oriented security.
- Audit and observability.
- Deployment and operations toolkit.
- Validated recovery and backup.

## Milestone M5 — Industrialized Platform

Expected result:

- Advanced orchestration.
- Sandboxes and evaluations.
- Multi-client deployment capabilities.
- Advanced FinOps.
- Advanced scaling and federation.

---

# 14. Engineering governance

Every build increment must produce:

1. Implementation.
2. Tests.
3. Documentation.
4. Database migration where required.
5. Configuration updates where required.
6. Security validation.
7. Acceptance evidence.
8. Git commit message.

Recommended commit format:

```text
<type>(<scope>): <description>
```

Examples:

```text
feat(platform): implement tenant management
feat(runtime): add governed agent execution
feat(security): enforce tool authorization
test(runtime): add workflow recovery tests
docs(architecture): update execution architecture
```

Architecture changes must be documented through ADRs.

Security-sensitive changes require explicit review before acceptance.

---

# 15. Initial implementation priorities

The first implementation sequence is:

| Priority | Build | Deliverable |
|---|---|---|
| P0 | BUILD-01 | Repository foundation |
| P0 | BUILD-02 | FastAPI foundation |
| P0 | BUILD-03 | React foundation |
| P0 | BUILD-04 | PostgreSQL |
| P0 | BUILD-05 | RabbitMQ |
| P0 | BUILD-06 | Object storage |
| P0 | BUILD-07 | Docker Compose |
| P0 | BUILD-08 | Logging and health |
| P0 | BUILD-09 | Development scripts |
| P0 | BUILD-10 | Foundation validation |

After BUILD-10, proceed to the core domain and platform services.

The implementation must remain incremental: complete and validate one build increment before starting the next dependent increment.

---

# 16. Open implementation specifications

The following subjects require technical specification before their corresponding implementation:

- Exact workflow engine and LangGraph integration boundary.
- Celery worker topology and task delivery semantics.
- Event Bus and task queue separation.
- Tenant isolation profile and PostgreSQL RLS strategy.
- Plugin and connector process isolation.
- Immutable audit storage implementation.
- Deployment topology for the first client.
- Availability, RPO and RTO targets.
- OPA policy deployment and policy lifecycle.
- Exact LLM providers and model entitlement rules.

These specifications must not silently change the approved architecture decisions.

---

# 17. Success criteria

Agent Fabric implementation is successful when:

- The platform can be deployed reproducibly.
- Client and team boundaries are enforced.
- Agents and workflows are centrally governed.
- Agent versions are immutable and controlled.
- LLM usage passes through the LLM Gateway.
- Tool execution requires explicit authorization.
- All write operations require valid human approval.
- Execution state is durable and recoverable.
- Every execution is traceable.
- Costs are measurable where provider information is available.
- The first pipeline scenario works end to end.
- The platform can be operated and supported by the client.

**Final principle:** Build the smallest complete governed execution platform first. Expand capabilities only after the previous milestone is implemented, tested and accepted.
