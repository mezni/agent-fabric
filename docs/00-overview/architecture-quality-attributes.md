# Agent Fabric — Architecture Quality Attributes

**Document:** Architecture Quality Attributes  
**Path:** `docs/00-overview/architecture-quality-attributes.md`  
**Status:** Proposed Quality Baseline  
**Version:** 1.0

---

## 1. Purpose

This document defines the quality attributes and non-functional requirements (NFRs) of Agent Fabric.

It translates architectural principles into measurable requirements that guide:

- Architecture and implementation decisions.
- Infrastructure sizing.
- Security engineering.
- Performance testing.
- Operational readiness.
- Production acceptance.

The requirements are classified as:

- **Validated architectural invariant:** Must be preserved.
- **Initial target:** A starting target requiring measurement or client validation.
- **Proposed target:** A recommendation that needs formal approval.
- **TBD:** Requires further specification.

## 2. Quality Attribute Overview

| Attribute | Priority | Main objective |
|---|---|---|
| Security | Critical | Prevent unauthorized access and execution |
| Tenant isolation | Critical | Prevent cross-client data access |
| Reliability | Critical | Preserve execution integrity |
| Auditability | Critical | Provide complete execution evidence |
| Performance | High | Provide responsive platform interactions |
| Availability | High | Maintain operational continuity |
| Scalability | High | Support growing users and workloads |
| Observability | High | Explain and diagnose executions |
| Maintainability | High | Support controlled platform evolution |
| Interoperability | High | Integrate enterprise systems and assistants |
| Data governance | High | Protect and control enterprise information |
| Cost efficiency | High | Measure and control platform consumption |
| Usability | Medium | Support administrators, developers and business users |
| Internationalization | Medium | Support multiple languages and locales |

## 3. Security

### 3.1 Security Objectives

Agent Fabric must:

- Authenticate every external request.
- Authorize every protected operation.
- Enforce least privilege.
- Separate user, agent and technical identities.
- Prevent agents from granting themselves permissions.
- Require human approval for all write operations.
- Protect secrets and sensitive information.
- Isolate plugin execution.
- Protect audit evidence.

### 3.2 Security Quality Scenarios

| ID | Scenario | Expected response |
|---|---|---|
| SEC-01 | An unauthenticated user requests a protected API | Reject with 401 |
| SEC-02 | An authenticated user requests an unauthorized operation | Reject with 403 |
| SEC-03 | An agent requests a tool outside its permissions | Reject before execution |
| SEC-04 | An agent changes its declared permissions | Ignore self-granted permissions |
| SEC-05 | An agent requests a write operation | Require valid human approval |
| SEC-06 | Approved parameters change before execution | Invalidate approval |
| SEC-07 | Permission is revoked after approval | Re-evaluate and deny execution |
| SEC-08 | A plugin attempts to access host resources | Sandbox prevents unauthorized access |
| SEC-09 | An LLM response contains malicious instructions | Deterministic security controls remain effective |
| SEC-10 | A secret is referenced by an agent | Resolve through an authorized Secret Provider without exposing the value to the LLM |

### 3.3 Security Requirements

- Default-deny authorization.
- Policy enforcement on the server side.
- RBAC + ABAC + Policy-as-Code.
- Execution-time authorization.
- Secure identity propagation.
- External secret management.
- API and MCP security validation.
- Prompt injection and data exfiltration defenses.
- SAST, DAST, SCA and infrastructure scanning.
- Critical vulnerability release blocking.

**Acceptance criteria:** No protected tool operation can execute without successful authentication, authorization and all required approval checks.

## 4. Tenant Isolation

### 4.1 Objectives

Agent Fabric supports logical and physical isolation according to deployment requirements.

### 4.2 Requirements

| ID | Requirement |
|---|---|
| TEN-01 | Every tenant-scoped resource must have an identifiable client context. |
| TEN-02 | Tenant context must be established server-side. |
| TEN-03 | Client isolation must apply to APIs, data, agents, configurations and executions. |
| TEN-04 | PostgreSQL RLS must protect applicable shared database deployments. |
| TEN-05 | Cross-client access must be denied by default. |
| TEN-06 | Tenant isolation must be tested independently of UI behavior. |
| TEN-07 | Dedicated deployments must support client-specific operational boundaries. |

### Quality Scenario

**Stimulus:** A user from Client A attempts to access a resource belonging to Client B.

**Expected response:** The request is denied, the event is recorded, and no Client B information is returned.

**Acceptance criteria:** Cross-tenant negative tests pass for every tenant-scoped API and persistence access path.

## 5. Performance and Responsiveness

### 5.1 Initial Targets

| Metric | Initial target |
|---|---|
| Concurrent users | 50 |
| Direct API response | Less than 3 seconds, excluding LLM processing |
| Health endpoint | Proposed p95 below 500 ms |
| Authorization evaluation | Proposed p95 below 200 ms |
| Execution status retrieval | Proposed p95 below 1 second |

The additional p95 values are proposed engineering targets and require validation through load testing.

### 5.2 Performance Requirements

- External LLM latency must be measured separately from platform processing.
- API endpoints must support pagination for large result sets.
- Long-running workflows must execute asynchronously.
- Approval waiting must not occupy a worker.
- Background workloads must not block interactive requests.
- Database queries must be monitored.
- Resource-intensive operations must support quotas and admission control.

### 5.3 Quality Scenario

**Stimulus:** Fifty users concurrently interact with the platform.

**Expected response:** Normal platform API operations remain within the agreed latency targets, excluding external LLM response time.

**Acceptance criteria:** Load tests validate latency, throughput, error rate and resource utilization.

## 6. Availability and Reliability

### 6.1 Availability Targets

| Component | Target | Status |
|---|---:|---|
| Overall platform | 99.5% | Initial target to validate |
| API services | 99.9% | V36 baseline target; reconciliation required |
| Workflow execution | TBD | To define |
| Approval service | TBD | To define |
| Connector execution | TBD | Depends on external systems |

These targets must not be interpreted as a finalized service-level agreement.

### 6.2 Reliability Requirements

- Durable workflow state.
- Idempotent execution where applicable.
- Controlled retries.
- Circuit breakers.
- Checkpoints.
- Recovery of interrupted workflows.
- Dead-letter handling.
- Graceful degradation.
- Explicit error classification.
- Compensation mechanisms where business operations require them.

### 6.3 Recovery Objectives

| Metric | Target |
|---|---|
| RPO | TBD |
| RTO | TBD |
| Backup frequency | TBD |
| Restore testing frequency | TBD |

### Quality Scenario

**Stimulus:** A worker crashes while executing a long-running workflow.

**Expected response:** The platform recovers the execution from durable state without unintentionally repeating completed non-idempotent operations.

**Acceptance criteria:** Recovery tests demonstrate safe resumption, duplicate protection and complete execution history.

## 7. Scalability and Capacity Management

### 7.1 Objectives

The architecture must support workload growth without requiring a complete redesign.

### 7.2 Requirements

- Independent scaling of background workers.
- Queue-based workload management.
- Admission control.
- Per-client and per-agent quotas.
- Priority scheduling.
- Backpressure.
- Resource monitoring.
- Capacity forecasting.
- Controlled concurrency.

### 7.3 Quality Scenario

**Stimulus:** An increase in scheduled and event-driven workloads creates a worker backlog.

**Expected response:** The platform applies admission control and scheduling policies, protects interactive services and exposes queue metrics.

**Acceptance criteria:** Stress tests demonstrate predictable degradation and controlled recovery.

## 8. Observability and Explainability

### 8.1 Objectives

Every platform-driven execution must be explainable and diagnosable.

The platform must provide a traceable relationship between:

`User → Agent → Workflow → Tool → Connector → LLM`

### 8.2 Requirements

| ID | Requirement |
|---|---|
| OBS-01 | Generate a correlation ID for every execution. |
| OBS-02 | Trace agent and workflow steps. |
| OBS-03 | Trace tool calls and connector interactions. |
| OBS-04 | Capture LLM provider and model metadata. |
| OBS-05 | Record policy decisions. |
| OBS-06 | Record approval lifecycle events. |
| OBS-07 | Measure execution duration and resource consumption. |
| OBS-08 | Attribute measurable costs to execution dimensions. |
| OBS-09 | Keep audit evidence separate from technical traces. |
| OBS-10 | Support secure diagnostic export. |

### 8.3 Quality Scenario

**Stimulus:** An administrator investigates a failed agent execution.

**Expected response:** The administrator can identify the execution path, involved tools, authorization decisions, approval status, errors and available cost information.

**Acceptance criteria:** A complete execution can be reconstructed from the trace and audit records without exposing unauthorized secrets or data.

## 9. Auditability and Compliance

### Requirements

- Record security-relevant events.
- Preserve approval evidence.
- Record tool execution decisions and outcomes.
- Record agent and configuration versions.
- Protect audit records from unauthorized modification.
- Apply retention and deletion policies.
- Support legal hold where required.
- Support secure export for investigations.

### Quality Scenario

**Stimulus:** An auditor requests evidence for a sensitive write operation.

**Expected response:** The platform provides the requesting identity, agent version, action parameters, policy decision, approver, approval evidence, execution outcome and timestamps.

**Acceptance criteria:** The audit record is complete, attributable and protected against unauthorized modification.

## 10. Data Governance and Privacy

### Objectives

Enterprise information must remain protected throughout ingestion, retrieval, execution and retention.

### Requirements

- Data classification.
- Encryption in transit and at rest.
- Document-level authorization.
- Data minimization.
- Configurable retention.
- Data deletion and legal hold.
- Data lineage and provenance.
- Residency controls.
- Controlled diagnostic exports.
- Prevention of unauthorized data transmission to LLM providers.

### RAG-Specific Requirement

Access control must be applied before retrieved document passages enter an LLM context.

### Quality Scenario

**Stimulus:** A user asks a question about a document outside their authorization scope.

**Expected response:** The retrieval service excludes the document before LLM context construction.

**Acceptance criteria:** Tests demonstrate that unauthorized document content cannot appear in model context or generated answers.

## 11. Maintainability and Evolvability

### Requirements

- Explicit module boundaries.
- Versioned APIs and contracts.
- Automated tests.
- Dependency management.
- Schema migrations.
- Configuration validation.
- Backward compatibility.
- Controlled deprecation.
- Architecture Decision Records.
- Documentation synchronized with implementation.

### Quality Scenario

**Stimulus:** A new connector is introduced.

**Expected response:** The connector can be implemented through the connector contracts without changing unrelated runtime or governance modules.

**Acceptance criteria:** Connector tests and contract compatibility tests pass independently.

## 12. Interoperability

### Requirements

- REST APIs through OpenAPI.
- MCP tool contracts.
- Event contracts using JSON Schema.
- Connector contracts.
- External provider adapters.
- Versioned interfaces.
- Authentication and authorization across interfaces.
- Compatibility tests.

### Quality Scenario

**Stimulus:** An external IDE assistant requests an authorized MCP tool.

**Expected response:** Agent Fabric validates the request, enforces the relevant policies and executes the capability through the governed tool boundary.

**Acceptance criteria:** The same authorization and approval rules apply whether a tool is invoked through REST, MCP or platform-driven execution.

## 13. Cost Efficiency and FinOps

### Objectives

Agent Fabric must provide measurable consumption and controlled execution budgets.

### Requirements

- Measure LLM usage where routed through the gateway.
- Measure tool and workflow execution.
- Track usage by client, team, user and agent.
- Apply budgets and quotas.
- Support showback and future chargeback.
- Distinguish measured, estimated and billed costs.
- Identify failed and wasteful executions.
- Support model selection based on cost and policy.

### Quality Scenario

**Stimulus:** An agent exceeds its configured execution budget.

**Expected response:** The platform applies the configured budget policy and records the decision.

**Acceptance criteria:** Usage is attributable within the platform's measurement boundaries, and budget enforcement is testable.

**Limitation:** Copilot's internal model usage cannot automatically be attributed by the Agent Fabric LLM Gateway.

## 14. Usability and Accessibility

### Requirements

- Clear separation between administrator, user and approver experiences.
- Visible execution status.
- Understandable approval details.
- Clear error messages.
- Searchable agent catalog.
- Accessible navigation and interaction.
- Responsive interfaces.
- Explicit indication of sensitive operations.

### Quality Scenario

**Stimulus:** An approver receives a request for a sensitive operation.

**Expected response:** The approver can identify the requester, operation, parameters, business context and consequences before deciding.

**Acceptance criteria:** User acceptance tests confirm that approvers can understand the requested action without needing technical database or runtime access.

## 15. Internationalization

### Requirements

- English as the initial interface language.
- French support as a progressive capability.
- Externalized translation resources.
- Locale-aware dates and numbers.
- Time-zone-aware scheduling.
- Per-user or per-client language preferences.
- Configurable agent response language.

## 16. Quality Attribute Trade-offs

Architecture decisions must consider the following trade-offs.

| Trade-off | Architectural approach |
|---|---|
| Security vs performance | Cache carefully, but re-evaluate critical authorization decisions at execution time |
| Availability vs consistency | Preserve approval and execution integrity over unsafe availability shortcuts |
| Scalability vs simplicity | Start modular, distribute workers, extract services when justified |
| Flexibility vs governance | Declarative extensibility with centrally controlled publication |
| Cost vs model quality | Model routing with evaluations and budget controls |
| Observability vs privacy | Collect sufficient evidence while minimizing sensitive payload retention |
| Autonomy vs federation | Keep Customer Plane operational without Control Plane connectivity |

## 17. Verification Strategy

Quality attributes must be validated continuously.

| Validation type | Purpose |
|---|---|
| Unit tests | Validate business and security logic |
| Integration tests | Validate module and external system interactions |
| Contract tests | Validate API, MCP and connector compatibility |
| Authorization tests | Validate RBAC, ABAC and policy enforcement |
| Tenant isolation tests | Detect cross-client access |
| Security tests | Detect vulnerabilities and attack paths |
| Load tests | Validate performance and capacity |
| Resilience tests | Validate recovery and failure handling |
| Audit tests | Validate completeness and integrity |
| Evaluation tests | Validate agent quality and safety |
| User acceptance tests | Validate business usability |

Critical security failures must block release.

## 18. Open NFR Decisions

The following requirements must be formally clarified before production acceptance.

| ID | Open question |
|---|---|
| NFR-01 | Confirm overall availability and component SLOs. |
| NFR-02 | Define RPO and RTO. |
| NFR-03 | Define production concurrency and workload profiles. |
| NFR-04 | Define API p95/p99 targets per endpoint category. |
| NFR-05 | Define workflow recovery guarantees. |
| NFR-06 | Define audit retention and WORM retention requirements. |
| NFR-07 | Define data residency and LLM provider restrictions. |
| NFR-08 | Define tenant isolation profiles per client. |
| NFR-09 | Define cost measurement accuracy and attribution boundaries. |
| NFR-10 | Define production support and incident response targets. |

## 19. Final Quality Baseline

Agent Fabric must be:

- Secure by default.
- Tenant-isolated.
- Governed at execution time.
- Auditable.
- Observable.
- Resilient to partial failures.
- Scalable through controlled workload distribution.
- Evolvable through modular contracts.
- Interoperable with enterprise systems and AI assistants.
- Cost-aware.

These quality attributes are architectural requirements, not optional enhancements.

Production readiness requires evidence that the relevant requirements have been tested and accepted.
