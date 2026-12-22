# Agent Fabric — Architecture Baseline Reconciliation

**Document:** Architecture Baseline Reconciliation  
**Status:** Proposed reconciliation  
**Version:** 1.0  
**Scope:** Previous V36 baseline and validated decisions D01–D47

---

## 1. Purpose

This document reconciles the existing V36 architecture baseline (ADR-000 to ADR-036) with the 47 architecture decisions validated subsequently.

The objective is to establish one coherent architecture baseline without silently discarding previously established security, operational or technical constraints.

This reconciliation distinguishes:

- Compatible decisions.
- Complementary decisions.
- Decisions requiring clarification.
- Potential conflicts requiring explicit resolution.

No unresolved technical choice is considered automatically approved.

## 2. Reconciliation principles

The following rules apply:

1. Preserve previously validated security invariants unless explicitly superseded.
2. Prefer the newer decision when it explicitly replaces an earlier direction.
3. Treat implementation technologies as replaceable where an abstraction has been accepted.
4. Distinguish architectural capabilities from their implementation technologies.
5. Keep unresolved points visible until explicitly validated.
6. Maintain traceability between decisions, components and implementation work.

## 3. Reconciliation matrix

### 3.1 Platform and execution

| New decision | Existing baseline | Relationship | Reconciliation |
|---|---|---|---|
| D01 — Hybrid Copilot/platform | V16, V18 | Complementary | Preserve IDE experience and governed platform execution. |
| D02 — Dual intelligence modes | V6, V12 | Complementary | Support Copilot-driven and platform-driven reasoning. |
| D03 — Three agent types | V6, V25 | Complementary | Preserve workflow and autonomous execution capabilities. |
| D04 — Federated catalog | V5, V18 | Complementary | Retain central governance and introduce Global/Client/Team scopes. |
| D05 — Hybrid deployment | V11 | Requires clarification | Customer Plane autonomy remains mandatory; optional Control Plane is compatible. |
| D06 — Low-Code + GitOps | V28, V29, V32 | Complementary | Reuse declarative configuration, validation and promotion capabilities. |
| D07 — RBAC + ABAC + Policy-as-Code | V1, V12, V34 | Compatible | Preserve OPA fail-closed authorization. |
| D08 — Advanced HITL | V34 | Complementary | Preserve SoD, no self-approval and approval integrity. |
| D09 — Broker abstraction | V8, V27 | Complementary | Separate business event architecture from task execution infrastructure. |
| D10 — Workflow engine abstraction | V6, V22 | Requires clarification | LangGraph can remain the initial engine behind an orchestration interface. |
| D11 — LLM Gateway | V12, V31 | Compatible | Preserve model registry, routing policies and provider governance. |
| D12 — Federated knowledge | V26 | Complementary | Extend the existing secure RAG architecture. |
| D13 — Connector SDK | V7, V33 | Complementary | Reuse Tool Gateway and Plugin Runtime security boundaries. |
| D14 — AgentOps | V10, V21, V24 | Compatible | Preserve separation between technical telemetry and audit evidence. |

### 3.2 Governance and lifecycle

| New decision | Existing baseline | Relationship | Reconciliation |
|---|---|---|---|
| D15 — Release management | V13, V28 | Compatible | Preserve immutable releases, promotion and rollback. |
| D16 — Proactive scheduling | V6, V14 | Complementary | Scheduling must use the existing quotas and execution controls. |
| D17 — Notification Hub | V20 | Complementary | Integrate with incident and operational notification capabilities. |
| D18 — SecretProvider | V11, V1 | Compatible | Preserve Azure Key Vault support and provider abstraction. |
| D19 — Hierarchical configuration | V28, V29 | Compatible | Extend platform/client/team configuration inheritance. |
| D20 — Agent Security Runtime | V4, V23 | Compatible | Preserve sandboxing and deterministic runtime controls. |
| D21 — API + MCP + BFF | V7, V16, V18 | Complementary | Reuse the existing gateway and interface capabilities. |
| D22 — HA and DR | V11, V20, V22 | Requires clarification | Preserve infrastructure HA and define service-level recovery objectives. |
| D23 — Plugin SDK | V33 | Compatible | Preserve isolated plugin execution; no third-party code loaded into FastAPI. |
| D24 — Data Governance | V3, V21, V26 | Compatible | Preserve classification, retention and immutable audit evidence. |
| D25 — Evaluation Platform | V9, V24, V35 | Compatible | Preserve mandatory quality gates and risk-proportionate evaluation. |
| D26 — Capability Management | V29 | Complementary | Extend feature flags with dependency and entitlement management. |
| D27 — Platform Lifecycle | V13, V19 | Complementary | Extend release management to platform upgrades and compatibility. |
| D28 — Multi-agent orchestration | V25 | Compatible | Preserve bounded delegation and anti-cycle controls. |
| D29 — External interoperability | V25 | Requires clarification | A2A remains conditional on an explicit interoperability requirement. |
| D30 — Deployment Kit | V15 | Complementary | Extend the deployment factory with customer installation and validation. |
| D31 — FinOps and billing | V14 | Complementary | Extend quotas and usage tracking into allocation and chargeback. |
| D32 — Development sandbox | V4, V9, V15 | Complementary | Reuse sandbox and evaluation capabilities across environments. |
| D33 — Capacity management | V14, V27 | Compatible | Preserve fair scheduling, quotas and bounded scaling. |
| D34 — Developer Portal | V16, V17, V18 | Complementary | Consolidate discovery and documentation for authorized consumers. |
| D35 — PromptOps | V24, V31 | Complementary | Version and evaluate prompts independently from model releases. |
| D36 — Runtime configuration | V28, V29, V30 | Complementary | Preserve immutable snapshots and controlled configuration activation. |
| D37 — Agent resilience | V22 | Compatible | Extend runtime resilience with recovery and compensation policies. |

### 3.3 Deployment, data and enterprise integration

| New decision | Existing baseline | Relationship | Reconciliation |
|---|---|---|---|
| D38 — Modular monolith | V11, V15 | Complementary | Organize application modules independently while retaining distributed workers. |
| D39 — Hybrid tenant isolation | V0, V2, V3 | Requires clarification | Define supported logical and physical deployment profiles. |
| D40 — Hybrid persistence | V3, V8, V21, V26, V27 | Complementary | PostgreSQL remains the transactional foundation; preserve WORM audit storage. |
| D41 — Hybrid RAG + reranking | V26 | Complementary | Extend retrieval with lexical search, reranking and stronger access filtering. |
| D42 — IAM federation | V1, V34 | Compatible | Preserve Entra ID and extend provider support. |
| D43 — Hybrid integration | V7, V8, V27 | Complementary | Reuse Tool Gateway, event infrastructure and reconciliation capabilities. |
| D44 — Continuous Security Engineering | V15, V23, V35 | Complementary | Extend existing runtime security into continuous delivery validation. |
| D45 — Contract-First | V13, V18, V33 | Complementary | Establish centralized contracts and independent interface versioning. |
| D46 — Internationalization | No explicit equivalent | New capability | Introduce i18n conventions in frontend and backend. |
| D47 — Customer Operations Toolkit | V20 | Compatible | Extend the existing Platform Operations Layer with customer autonomy. |

## 4. Critical reconciliation points

The following points require explicit treatment in the consolidated architecture.

### R01 — Tenant isolation and deployment topology

**Related decisions:** D05, D38, D39  
**Existing baseline:** V0, V2, V3, V11

The previous architecture describes a single-tenant installation per client, with PostgreSQL RLS and server-derived execution context.

D39 introduces configurable logical and physical isolation.

**Proposed reconciliation:**

Support two deployment profiles:

- Dedicated Customer Plane: one installation per client, with dedicated data and secrets.
- Shared deployment profile: multiple client contexts in one installation, with strict logical isolation and database-level enforcement.

Both profiles must preserve:
- Server-derived tenant context.
- PostgreSQL RLS where applicable.
- Fail-closed behavior.
- No cross-client access.
- Separate secrets and authorization contexts.

**Status:** Requires explicit technical specification before implementation.

### R02 — Workflow orchestration and LangGraph

**Related decisions:** D03, D10, D28, D37  
**Existing baseline:** V6, V22, V25

The previous architecture identifies LangGraph as the primary orchestration engine.

D10 introduces a workflow engine abstraction.

**Proposed reconciliation:**

- LangGraph remains the initial platform-driven agent orchestration implementation.
- Workflow execution is exposed through an engine abstraction.
- Durable workflow state and recovery are handled through the selected persistence and execution infrastructure.
- Alternative engines can be introduced without changing business contracts.
- Copilot-driven reasoning remains outside the platform's control.

**Status:** Compatible, with implementation details to be specified.

### R03 — Event Bus versus Celery

**Related decisions:** D09, D10, D43  
**Existing baseline:** V6, V8, V27

The previous architecture uses Celery workers and a transactional outbox.

D09 introduces a broker abstraction.

**Proposed reconciliation:**

Keep distinct responsibilities:

- Event Bus: distribution of business and integration events.
- Task Queue: dispatch of background execution tasks.
- Workflow Engine: durable orchestration and workflow state.
- Transactional Outbox: reliable publication of events following database transactions.

Celery can remain an initial task execution technology. It must not become the implicit definition of the business event architecture.

**Status:** Requires detailed interface and technology mapping.

### R04 — Persistence and immutable audit

**Related decisions:** D14, D21, D24, D40  
**Existing baseline:** V3, V8, V21, V26

The new persistence architecture makes PostgreSQL the transactional foundation.

The previous baseline additionally specifies Azure Blob WORM for immutable audit evidence.

**Proposed reconciliation:**

- PostgreSQL: transactional application data and audit outbox.
- Object Storage: documents and artifacts.
- pgvector: initial vector retrieval.
- Redis: cache and temporary data.
- OpenTelemetry backend: technical telemetry.
- WORM-capable storage: immutable audit evidence.

The WORM audit capability must not be replaced by ordinary application logs or mutable database records.

**Status:** Compatible, subject to defining retention and export policies.

### R05 — Availability and recovery objectives

**Related decisions:** D22, D33, D47  
**Existing baseline:** V11, V20, V22

The previous architecture includes infrastructure HA and initial service-level targets. D22 establishes an initial platform availability target of 99.5%.

The earlier operational material also contains service-specific targets, including an API availability target of 99.9%.

**Proposed reconciliation:**

Do not treat these figures as automatically equivalent.

Define separately:
- Platform availability target.
- Individual service SLOs.
- Contractual SLA, if applicable.
- RPO and RTO by service and data category.

Targets must be validated against the first client's operational requirements.

**Status:** Open for operational specification.

### R06 — Plugin isolation

**Related decisions:** D13, D20, D23, D30  
**Existing baseline:** V4, V33

The previous architecture explicitly prohibits loading third-party code directly into the FastAPI process.

**Proposed reconciliation:**

Retain isolated plugin execution using a controlled runtime or sandbox.

Plugin installation and activation must require:
- Administrative authorization.
- Manifest validation.
- Compatibility validation.
- Security validation.
- Explicit permissions.
- Runtime isolation.

**Status:** Compatible. Existing security invariant remains mandatory.

### R07 — A2A interoperability

**Related decisions:** D28, D29  
**Existing baseline:** V25

The previous baseline treats external A2A interoperability as conditional rather than an initial requirement.

**Proposed reconciliation:**

- Preserve MCP and API integration as the initial interoperability mechanisms.
- Support internal multi-agent delegation through governed platform contracts.
- Introduce external A2A only when a concrete inter-platform or inter-organization requirement justifies it.
- Apply the same identity, authorization, quota and audit controls to external agents.

**Status:** Compatible, with progressive activation.

## 5. Preserved architectural invariants

The following V36 invariants remain part of the architecture baseline:

### Security and trust

- Default deny and fail-closed authorization.
- No secrets in agent definitions, registries or manifests.
- Server-side context derivation.
- PostgreSQL RLS where applicable.
- Separation of AgentOps and immutable audit evidence.
- Deterministic security controls independent of LLM decisions.
- No execution of untrusted plugin code inside the FastAPI process.

### Governance and separation of duties

- DEV and BI teams are consumers and requesters, not production publishers.
- Administrative privileges are controlled.
- PIM/JIT is used where available and required.
- No self-approval of sensitive changes.
- Critical changes are bound to the exact approved content.
- Auditors have read-only access.

### Controlled evolution

- Immutable release artifacts.
- Compatibility checks before promotion.
- Mandatory evaluations.
- Controlled rollback.
- Explicit deprecation and dependency impact analysis.
- No automatic mutation of production prompts.

## 6. Proposed consolidated technology direction

This section records the current architectural direction, not a final technology procurement decision.

| Capability | Current direction | Status |
|---|---|---|
| Backend | Python + FastAPI | Existing baseline |
| Application structure | Modular monolith | Accepted D38 |
| Agent orchestration | LangGraph initial implementation behind abstractions | Reconciliation |
| Background workers | Celery as existing implementation candidate | Reconciliation |
| Transactional database | PostgreSQL | Accepted D40 |
| Vector retrieval | pgvector initially | Accepted D40 |
| Cache | Redis | Accepted D40 |
| Object storage | S3-compatible or Azure Blob depending on deployment | To specify |
| IAM | OIDC/OAuth 2.0; Entra ID first | Accepted D42 |
| Authorization | RBAC + ABAC + OPA/Policy-as-Code | Accepted D07 |
| Secrets | Provider-independent SecretProvider; Azure Key Vault first | Accepted D18 |
| Observability | OpenTelemetry-compatible stack | Accepted D14 |
| Audit evidence | WORM-capable storage | Preserved V21 invariant |
| API contracts | OpenAPI and JSON Schema | Accepted D45 |
| Container deployment | Customer-specific deployment profiles | To specify |

## 7. Open technical specifications

The architecture decisions establish direction, but the following implementation-level specifications remain necessary:

| ID | Topic | Required output |
|---|---|---|
| OTS-01 | Tenant deployment profiles | Logical and dedicated deployment reference architectures |
| OTS-02 | Workflow engine | LangGraph adapter and durable workflow execution design |
| OTS-03 | Event and task infrastructure | Event Bus, Celery and Outbox responsibility mapping |
| OTS-04 | Data architecture | Logical data domains, schemas and storage boundaries |
| OTS-05 | Audit architecture | WORM storage, evidence format and retention |
| OTS-06 | Availability | Service SLOs, RPO and RTO |
| OTS-07 | Plugin runtime | Isolation technology and execution contract |
| OTS-08 | API governance | Contract registry and compatibility pipeline |
| OTS-09 | Security architecture | Trust boundaries and security control mapping |
| OTS-10 | Customer deployment | Supported deployment profiles and installation topology |

## 8. Reconciliation outcome

The V36 baseline and D01–D47 are broadly compatible.

The main architectural refinements are:

1. Configurable tenant isolation rather than one mandatory isolation topology.
2. Modular monolith with controlled service extraction.
3. Explicit separation of workflow orchestration, task execution and event distribution.
4. Hybrid persistence with PostgreSQL as the transactional foundation.
5. Stronger RAG retrieval and document authorization.
6. Expanded IAM federation and contract governance.
7. Customer-autonomous operations.

The existing security, governance and audit invariants remain in force.

**This document is a reconciliation proposal. The identified open technical specifications must be resolved before declaring the consolidated target architecture fully baselined.**

---

**End of document.**
