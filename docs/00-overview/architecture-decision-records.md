# Agent Fabric — Architecture Decision Register

**Document:** Architecture Decision Records  
**Path:** `docs/00-overview/architecture-decision-records.md`  
**Status:** Consolidation draft — 47 decisions validated  
**Version:** 1.0  
**Project:** Agent Fabric

---

## 1. Purpose

This document consolidates the architecture decisions validated for Agent Fabric.

It establishes the architectural baseline for:
- Product architecture.
- Application and service boundaries.
- Security and governance.
- Agent execution and orchestration.
- Data management and integration.
- Deployment and operations.
- Progressive implementation.

Each decision records the selected option, the architectural direction and the main constraints.

## 2. Decision status

All 47 decisions have been validated.

| Status | Meaning |
|---|---|
| Proposed | Under discussion |
| Accepted | Validated architectural decision |
| Superseded | Replaced by a later decision |
| Deprecated | No longer applicable |

All decisions D01–D47 are currently **Accepted**.

## 3. Architecture decisions

### 3.1 Platform foundation and execution

| ID | Decision | Accepted direction |
|---|---|---|
| D01 | Platform role vs Copilot | Hybrid: Copilot remains the IDE assistant; Agent Fabric provides governed tools and autonomous execution. |
| D02 | Agent intelligence ownership | Both Copilot-driven and platform-driven execution modes coexist. |
| D03 | Agent execution types | Workflow, autonomous and hybrid agents. |
| D04 | Agent catalog | Federated catalog: Global, Client and Team, with centralized publication governance. |
| D05 | Platform deployment model | Progressive hybrid deployment: local demo, autonomous Customer Plane, optional Control Plane. |
| D06 | Administration model | Low-Code + GitOps using declarative, versioned YAML definitions. |
| D07 | Authorization model | RBAC + ABAC + Policy-as-Code, deny-by-default and least privilege. |
| D08 | Human approval | Advanced HITL approval engine; all write operations require valid approval. |
| D09 | Event architecture | Event-driven architecture with broker abstraction. |
| D10 | Workflow orchestration | Hybrid workflow orchestration with an engine abstraction and durable execution state. |
| D11 | LLM management | Central LLM Gateway with model registry, routing, budgets and usage tracking. |
| D12 | Memory and knowledge | Federated knowledge architecture: execution memory, session memory, RAG and live context. |
| D13 | SI integration | Extensible Connector SDK and centrally governed connector registry. |
| D14 | AgentOps | Integrated observability, audit, FinOps and evaluation platform. |

### 3.2 Governance, lifecycle and security

| ID | Decision | Accepted direction |
|---|---|---|
| D15 | Agent release management | Immutable versioned releases, mandatory evaluations, controlled promotion and rollback. |
| D16 | Scheduled agents | Governed proactive scheduling with concurrency, quota and budget controls. |
| D17 | Notifications | Event-driven Notification Hub with multiple channels and escalation. |
| D18 | Secrets and technical identities | Provider-independent SecretProvider; secrets externalized and technical identities separated. |
| D19 | Multi-client configuration | Hierarchical declarative configuration: Platform → Client → Team. |
| D20 | Agent and tool security | Complete Agent Security Runtime with Zero Trust, sandboxing and deterministic guardrails. |
| D21 | API and access interfaces | API Gateway + MCP Gateway + BFF, sharing governed business services. |
| D22 | High availability and disaster recovery | Resilience framework with backup, recovery, failover and DR/BCP capabilities. |
| D23 | Extension architecture | Modular Plugin SDK with controlled installation, validation and runtime isolation. |
| D24 | Data lifecycle | Complete Data Governance: classification, retention, lineage, export, erasure and residency. |
| D25 | Agent evaluation | Complete Agent Evaluation Platform with mandatory quality and security gates. |
| D26 | Client feature activation | Product Capability Management with feature flags, dependencies, entitlements and kill switches. |
| D27 | Platform lifecycle | Platform Lifecycle Management with controlled upgrades, compatibility checks and rollback. |
| D28 | Multi-agent interactions | Hybrid orchestration combining deterministic workflows and supervisor-driven delegation. |
| D29 | External agent interoperability | MCP + API/Events + A2A, with external agents untrusted by default. |
| D30 | Customer installation | Customer Deployment Kit with installation, configuration, validation and operations tooling. |
| D31 | FinOps and billing | FinOps + Billing & Chargeback, including cost allocation, showback and commercial analytics. |
| D32 | Agent development and testing | Isolated Agent Development & Testing Sandbox with simulation and reproducible test data. |
| D33 | Performance and capacity | Performance & Capacity Management with admission control, quotas, scaling and SLOs. |
| D34 | Documentation and discovery | Developer & Agent Portal with governed discovery, documentation and access requests. |
| D35 | Prompt governance | PromptOps with immutable versions, evaluation, promotion and usage tracking. |
| D36 | Runtime configuration | Runtime Configuration Management with immutable execution snapshots and emergency controls. |
| D37 | Agent resilience | Agent Resilience Framework with error classification, retries, circuit breakers, recovery and compensation. |

### 3.3 Deployment, data and enterprise integration decisions

| ID | Decision | Accepted direction |
|---|---|---|
| D38 | Internal deployment architecture | Modular monolith, designed for progressive extraction into microservices. |
| D39 | Multi-client isolation | Configurable hybrid isolation: logical or physical according to client requirements. |
| D40 | Data persistence | Hybrid persistence architecture with PostgreSQL as the transactional foundation. |
| D41 | RAG retrieval architecture | Hybrid retrieval combining vector and lexical search, reranking and access governance. |
| D42 | Identity and authentication | Hybrid IAM federation, with Entra ID as the first MVP provider. |
| D43 | Real-time data integration | Hybrid integration using webhooks, events, polling, APIs and reconciliation. |
| D44 | Security validation strategy | Continuous Security Engineering integrated into the SDLC and CI/CD. |
| D45 | API contract management | Contract-First with independent interface versioning and centralized governance. |
| D46 | Internationalization | Internationalized architecture from the beginning, with progressive language activation. |
| D47 | Support and operations | Hybrid operations model with a Customer Operations Toolkit and optional authorized central support. |

## 4. Detailed records for D38–D47

### D38 — Internal deployment architecture

**Status:** Accepted  
**Selected option:** C — Modular monolith evolving toward microservices.

**Decision:**

Agent Fabric will initially be implemented as a modular monolith. Business modules will have explicit responsibilities, interfaces and controlled dependencies.

**Implementation direction:**
- Demo: modular FastAPI backend.
- MVP: independent modules and distributed workers; critical services designed for separation.
- Industrialization: selective extraction into microservices when justified by scaling, isolation or operational requirements.

**Main constraint:** Microservices will not be introduced systematically without a demonstrated need.

### D39 — Multi-client isolation

**Status:** Accepted  
**Selected option:** C — Configurable hybrid isolation.

**Decision:**

The platform will support logical and physical isolation models according to client security, deployment and data-residency requirements.

**Principles:**
- Customer Plane autonomy.
- Isolation of client data, secrets, configurations and executions.
- Dedicated databases when required.
- No cross-client data sharing without explicit authorization.
- Deployment topology adapted to client requirements.

### D40 — Data persistence

**Status:** Accepted  
**Selected option:** C — Hybrid persistence with PostgreSQL as the foundation.

**Decision:**

PostgreSQL will be the primary transactional data store. Specialized storage will complement it.

| Data category | Selected technology or direction |
|---|---|
| Transactional and business data | PostgreSQL |
| Documents and artifacts | Object Storage |
| Initial vector retrieval | pgvector |
| Cache and temporary data | Redis |
| Technical observability | OpenTelemetry-compatible backend |
| Durable business events | Event Store when required |

Audit records remain distinct from technical traces and follow dedicated retention policies.

### D41 — RAG retrieval architecture

**Status:** Accepted  
**Selected option:** C — Hybrid retrieval with reranking and governance.

**Decision:**

The retrieval architecture will combine lexical and vector search, result fusion, reranking and document-level authorization.

**Processing flow:**
1. Query processing.
2. Optional query expansion.
3. Hybrid retrieval.
4. Metadata filtering.
5. Document access-control validation.
6. Result fusion.
7. Reranking.
8. Context assembly.
9. Citation and provenance.
10. Retrieval evaluation.

**Security invariant:** Unauthorized document passages must never be sent to the LLM.

### D42 — Identity and authentication

**Status:** Accepted  
**Selected option:** C — Hybrid IAM federation.

**Decision:**

External IAM federation is the primary authentication model.

**Principles:**
- OIDC and OAuth 2.0.
- SAML 2.0 when required.
- Microsoft Entra ID as the first MVP provider.
- Support for other compatible identity providers.
- Local accounts only for explicitly authorized emergency scenarios.
- Separation of user, agent and technical identities.
- Controlled identity propagation across API, MCP and connector calls.
- Centralized authorization using RBAC, ABAC and Policy-as-Code.

### D43 — Real-time data integration

**Status:** Accepted  
**Selected option:** C — Hybrid real-time integration.

**Decision:**

Agent Fabric will support multiple integration mechanisms according to the capabilities of each client system.

**Mechanisms:**
- Webhooks.
- Event Bus and message brokers.
- Polling for systems without event support.
- Synchronous APIs.
- Specialized enterprise connectors.
- Periodic reconciliation.

**Required controls:** Idempotency, duplicate detection, retries, DLQ, correlation identifiers, producer authentication, authorization and event traceability.

### D44 — Security validation strategy

**Status:** Accepted  
**Selected option:** C — Continuous Security Engineering.

**Decision:**

Security validation will be integrated throughout the software development lifecycle.

**Required capabilities:**
- Threat Modeling.
- Secure SDLC.
- SAST, DAST and SCA.
- IaC and container scanning.
- Secrets detection.
- API and MCP security testing.
- Prompt-injection and LLM security testing.
- Agent and tool authorization testing.
- Periodic penetration testing.
- Runtime security monitoring.
- Vulnerability management.

Critical security vulnerabilities block release or deployment.

### D45 — API contract management

**Status:** Accepted  
**Selected option:** C — Contract-First with independent versioning.

**Decision:**

Contracts will be defined before implementation and governed centrally.

**Contract standards:**
- OpenAPI for REST.
- JSON Schema for events and structured data.
- Versioned MCP contracts.
- Explicit connector contracts.
- Semantic Versioning.
- Automated compatibility testing.
- Deprecation and migration policies.
- Central contract registry.
- Client-level version traceability.

### D46 — Internationalization

**Status:** Accepted  
**Selected option:** C — Internationalized architecture with progressive activation.

**Decision:**

The platform will be internationalization-ready from the beginning.

**Principles:**
- English as the initial language.
- Progressive activation of French and other languages.
- Localized date, time, number and currency formats.
- Explicit timezone handling.
- Language preference by user and client.
- Translation resources separated from application code.
- Agent response language configurable according to client policy.

### D47 — Support and operations

**Status:** Accepted  
**Selected option:** C — Hybrid model with Customer Operations Toolkit.

**Decision:**

Each Customer Plane will include its own operational capabilities.

**Capabilities:**
- Admin Console.
- Health Monitoring.
- Diagnostics and health reports.
- Logs, traces and metrics.
- Backup and Restore.
- Version and upgrade management.
- Runbooks and maintenance procedures.
- Secure diagnostic export.
- Incident management and audit.
- Optional central support, only with explicit client authorization.

## 5. Cross-cutting architectural invariants

The following principles apply across all decisions:

1. **Customer autonomy:** each Customer Plane must operate without permanent Control Plane dependency.
2. **Least privilege:** permissions are explicit, scoped and deny-by-default.
3. **Authorization before execution:** agent definitions cannot grant themselves tool permissions.
4. **Human approval:** all write operations require valid HITL approval.
5. **Execution-time authorization:** permissions are re-evaluated before sensitive actions.
6. **Client isolation:** data, secrets, configurations and executions remain isolated.
7. **Traceability:** agent, workflow, tool, model and user activities are correlated.
8. **Immutable versioning:** published agents, prompts, workflows and configurations are versioned.
9. **Evaluation gates:** publication requires the relevant quality and security evaluations.
10. **Progressive delivery:** capabilities are implemented incrementally across Demo, MVP and Industrialization.
11. **Provider independence:** external services are accessed through explicit abstractions where justified.
12. **No security bypass:** fallback, retry, migration and recovery mechanisms cannot bypass authorization or HITL.

## 6. Progressive implementation principle

The decisions describe the target capabilities, not a requirement to implement every capability in the first release.

| Stage | Main objective |
|---|---|
| Demo | Validate the architecture with a small, executable end-to-end scenario. |
| MVP | Deliver the first production-relevant capabilities for the initial client. |
| Industrialization | Add advanced scalability, automation, resilience and enterprise integrations. |

Each implementation item must be traceable to one or more accepted decisions.

## 7. Reconciliation with previous architecture material

An earlier architecture consolidation exists under the V36 baseline, covering ADR-000 through ADR-036.

Before treating this document as the final authoritative architecture baseline, the following reconciliation is required:

- Compare the earlier ADR identifiers and decisions with D01–D47.
- Identify decisions that are equivalent, complementary or contradictory.
- Resolve deployment and tenant-isolation assumptions.
- Reconcile persistence, orchestration and infrastructure choices.
- Preserve historical decisions and record supersession explicitly.
- Establish a single canonical ADR numbering scheme.

No previous decision should be silently deleted or overwritten.

## 8. Change management

Any modification to an accepted decision must:
1. Identify the affected decision.
2. Explain the reason for change.
3. Describe the architectural impact.
4. Identify affected components and documents.
5. Record the replacement decision and its status.
6. Update the architecture diagrams and implementation traceability.

---

**End of document.**
