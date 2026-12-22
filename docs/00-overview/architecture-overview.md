# Agent Fabric — Architecture Overview

**Document:** Architecture Overview  
**Path:** `docs/00-overview/architecture-overview.md`  
**Status:** Target Architecture — Consolidated Baseline  
**Version:** 1.0

---

## 1. Purpose

This document describes the consolidated target architecture of Agent Fabric.

Agent Fabric is a federated, governed agent execution platform designed to be installed within multiple client environments and integrated with their information systems.

The platform provides a common foundation for:

- Discovering and managing governed agents.
- Executing workflows and autonomous agents.
- Exposing governed capabilities to IDE assistants such as GitHub Copilot.
- Integrating enterprise applications and internal services.
- Enforcing security policies and human approvals.
- Managing agent lifecycle, evaluation and publication.
- Monitoring executions, costs and operational health.
- Providing traceability and audit evidence.

The architecture supports both platform-driven agent execution and externally driven agent interactions.

## 2. Architectural Principles

| Principle | Description |
|---|---|
| Customer autonomy | Each Customer Plane operates independently without permanent Control Plane connectivity. |
| Central governance | Agent definitions, policies and releases are centrally governed within the client environment. |
| Zero Trust | Every request and tool execution is authenticated, authorized and validated. |
| Least privilege | Agents receive only explicitly authorized capabilities. |
| Human accountability | All write operations require human approval. |
| Declarative configuration | Agents and workflows are defined through versioned declarative artifacts. |
| Modular architecture | Start with a modular monolith and extract services when justified. |
| Observability by design | Executions, tool calls, decisions and costs are traceable. |
| Provider abstraction | LLMs, workflow engines, brokers and storage providers are accessed through interfaces. |
| Progressive deployment | Start with a local demonstration, then deploy an autonomous client installation. |

## 3. System Context

Agent Fabric sits between users, AI assistants, enterprise systems and governed execution capabilities.

```mermaid
flowchart TB
    Users["Users"]
    Copilot["GitHub Copilot / IDE"]
    Portal["Agent Fabric Portal"]
    Admin["Administration Console"]

    AF["Agent Fabric Customer Plane"]

    SI["Enterprise Information System"]
    Dev["Azure DevOps / GitHub"]
    Data["DWH / Data Pipelines"]
    Apps["Enterprise Applications"]
    LLM["Azure OpenAI / Local LLM"]

    Users --> Copilot
    Users --> Portal
    Users --> Admin

    Copilot <-->|Governed MCP tools| AF
    Portal <--> AF
    Admin <--> AF

    AF <--> SI
    AF <--> Dev
    AF <--> Data
    AF <--> Apps
    AF <--> LLM

    CP["Optional Agent Fabric Control Plane"]
    CP -.->|"Catalog and release distribution"| AF
```

The Customer Plane is the operational platform installed in the client's environment.

The Control Plane is optional. It may distribute approved catalogs, releases and global governance assets, but it is not required for normal runtime execution.

## 4. Deployment Architecture

### 4.1 Control Plane

The optional Control Plane provides federation capabilities across installations.

Responsibilities may include:

- Global agent catalog distribution.
- Approved release distribution.
- Shared platform metadata.
- Cross-installation governance coordination.
- Platform-level lifecycle management.

It must not become a runtime dependency for an autonomous Customer Plane.

### 4.2 Customer Plane

The Customer Plane is the complete operational installation.

It contains the runtime, governance, integrations, persistence and operational components required to execute agents and workflows.

Each customer installation can operate independently and apply its own:

- Identity provider.
- Authorization policies.
- LLM providers.
- Agent catalog.
- Integration connectors.
- Data governance rules.
- Security configuration.
- Cost and usage budgets.

## 5. Logical Architecture

```mermaid
flowchart TB
    subgraph CP["Optional Control Plane"]
        Federation["Federation Manager"]
        GlobalCatalog["Global Catalog"]
        ReleaseDist["Release Distribution"]
    end

    subgraph CUSTOMER["Customer Plane"]
        subgraph ACCESS["Access Layer"]
            APIGW["API Gateway"]
            MCPGW["MCP Gateway"]
            BFF["Backend for Frontend"]
            IAM["IAM Integration"]
        end

        subgraph GOVERNANCE["Governance Layer"]
            Policy["Policy Decision / Enforcement"]
            HITL["Approval Manager"]
            Config["Configuration Management"]
            Release["Agent Release Management"]
            Eval["Evaluation Platform"]
            Prompt["PromptOps"]
            Capability["Capability Management"]
        end

        subgraph EXECUTION["Execution Layer"]
            Registry["Agent Registry"]
            Runtime["Agent Runtime"]
            Orchestrator["Multi-Agent Orchestrator"]
            Workflow["Workflow Engine Adapter"]
            ToolGW["Tool Security / Execution Gateway"]
            Scheduler["Scheduler"]
        end

        subgraph INTEGRATION["Integration Layer"]
            ConnectorRegistry["Connector Registry"]
            ConnectorSDK["Connector SDK"]
            Adapters["External System Adapters"]
            LLMGW["LLM Gateway"]
            Knowledge["Knowledge / RAG Services"]
            Notifications["Notification Hub"]
        end

        subgraph OPS["AgentOps and Operations"]
            Observability["Observability"]
            Audit["Audit Management"]
            FinOps["FinOps and Cost Management"]
            Operations["Customer Operations Toolkit"]
        end

        APIGW --> IAM
        MCPGW --> IAM
        BFF --> IAM

        APIGW --> Registry
        MCPGW --> ToolGW
        BFF --> Registry

        Registry --> Runtime
        Runtime --> Orchestrator
        Runtime --> Workflow
        Runtime --> LLMGW
        Runtime --> Knowledge
        Runtime --> ToolGW

        ToolGW --> Policy
        ToolGW --> HITL
        ToolGW --> ConnectorRegistry
        ConnectorRegistry --> ConnectorSDK
        ConnectorSDK --> Adapters

        Runtime --> Observability
        ToolGW --> Audit
        Runtime --> FinOps
        HITL --> Notifications
        Scheduler --> Workflow

        Release --> Registry
        Eval --> Release
        Prompt --> Release
        Config --> Runtime
        Capability --> Policy
    end

    CP -.->|"Optional distribution"| CUSTOMER
```

This is a logical component view. It does not imply that every component must be deployed as a separate microservice.

## 6. Customer Plane Components

### 6.1 Access and Identity

Responsibilities:

- Authenticate users and external clients.
- Integrate with enterprise identity providers.
- Support OIDC/OAuth2 and SAML2 where required.
- Propagate authorized user context.
- Distinguish user, agent and technical identities.
- Enforce RBAC, ABAC and Policy-as-Code.

Initial MVP identity provider: Microsoft Entra ID.

### 6.2 API Gateway, MCP Gateway and BFF

The platform exposes different interfaces for different consumers.

| Component | Responsibility |
|---|---|
| API Gateway | REST API access and request governance. |
| MCP Gateway | Governed MCP tool exposure to external assistants. |
| BFF | Portal-specific backend operations. |

All interfaces must reuse the same authorization and business governance services.

No interface may bypass the Tool Security Gateway for protected tool execution.

### 6.3 Agent Registry and Release Management

The Agent Registry manages the governed catalog of agent definitions.

Agent scopes:

- Global.
- Client.
- Team.

Agent definitions are:

- Declarative.
- Version-controlled.
- Schema-validated.
- Immutable once released.
- Evaluated before publication.
- Promoted through controlled environments.

Teams may consume approved agents but cannot independently publish agents outside the governance process.

### 6.4 Agent Runtime

The Agent Runtime is responsible for executing agent definitions.

Its responsibilities include:

- Loading approved agent versions.
- Managing execution context.
- Applying runtime policies.
- Calling the LLM Gateway.
- Requesting authorized tools.
- Recording execution traces.
- Managing budgets and execution limits.

The runtime must not grant permissions to itself.

### 6.5 Workflow Orchestration

Workflow orchestration supports deterministic and dynamic execution.

The architecture defines a workflow-engine abstraction.

Main logical capabilities:

- Workflow Registry.
- Workflow Engine Adapter.
- Execution Manager.
- State Store.
- Approval Manager.
- Workflow Worker.
- Execution History.

LangGraph is an initial orchestration candidate from the previous architecture baseline. Its final role and integration boundaries must be confirmed during technical specification.

Durable workflow state and resumable execution are mandatory architectural capabilities.

### 6.6 Multi-Agent Orchestration

Supports coordinated execution across multiple agents.

The architecture combines:

- Deterministic workflow steps.
- Supervisor-based delegation.
- Explicit agent capabilities.
- Context minimization.
- Execution budgets.
- Shared governance and traceability.

Delegated agents cannot obtain privileges beyond those authorized for the initiating execution context.

### 6.7 Tool Security and Execution Gateway

This is a critical security boundary.

All protected tool calls must pass through this gateway.

Responsibilities:

1. Identify the requesting user, agent and execution.
2. Resolve the requested tool and operation.
3. Evaluate permissions and policies.
4. Validate input parameters.
5. Check whether human approval is required.
6. Verify the approval against the exact action parameters.
7. Re-evaluate authorization immediately before execution.
8. Execute through an approved connector.
9. Record the result and audit evidence.

An agent definition may declare a tool requirement, but cannot authorize itself to use that tool.

### 6.8 Connector SDK and Registry

The connector framework provides controlled integration with enterprise systems.

Target integrations include:

- GitHub and GitLab.
- Azure DevOps.
- Databases.
- REST APIs.
- MCP tools.
- Enterprise business applications.
- Internal platform services.
- Data platforms and pipelines.

Connectors must have versioned contracts, explicit permissions, externalized secrets and controlled lifecycle management.

Plugin code must execute outside the FastAPI process in an isolated runtime.

### 6.9 LLM Gateway

The LLM Gateway centralizes platform-controlled LLM access.

Responsibilities:

- Provider abstraction.
- Model registry and routing.
- Provider-specific adapters.
- Token and usage metering.
- Budget enforcement.
- Model evaluation.
- Request tracing.
- Policy-based provider selection.

Potential providers include Azure OpenAI and local models such as Ollama.

Important limitation: Copilot's internal model calls are outside the Agent Fabric LLM Gateway and cannot automatically be measured or controlled by it.

### 6.10 Knowledge and RAG Services

Knowledge services provide governed access to enterprise information.

The retrieval pipeline supports:

- Document ingestion.
- Classification and metadata extraction.
- Lexical retrieval.
- Vector retrieval.
- Result fusion.
- Reranking.
- Document-level authorization.
- Citation and provenance tracking.

Access checks must occur before retrieved passages are sent to an LLM.

### 6.11 Governance Services

Governance includes:

- Policy Management.
- Human Approval Management.
- Agent Release Management.
- Configuration Management.
- PromptOps.
- Evaluation Platform.
- Capability Management.
- Data Governance.
- Security Runtime.

Security policies are deterministic controls and must not depend exclusively on LLM behavior.

### 6.12 AgentOps and FinOps

AgentOps provides execution visibility and operational accountability.

It includes:

- Distributed tracing.
- Structured execution logs.
- Metrics.
- Audit evidence.
- Agent evaluation results.
- Cost allocation.
- Budget monitoring.
- Operational analytics.

Trace correlation should cover:

`User → Agent → Workflow → Tool → Connector → LLM`

Costs should be attributable, where measurable, to client, team, user, agent and execution.

Technical traces and immutable audit evidence are separate concerns.

### 6.13 Notification Hub

Provides event-driven notifications through supported channels:

- Web portal.
- Microsoft Teams.
- Email.
- Webhooks.

Notifications support approval requests, execution status, escalations and operational events.

A notification is not an approval. Approval must be recorded and validated through the approval service.

### 6.14 Customer Operations Toolkit

Provides the tools required to operate a Customer Plane:

- Health checks.
- Diagnostics.
- Logs, metrics and traces.
- Backup and restore.
- Upgrade management.
- Configuration validation.
- Incident support.
- Secure diagnostic exports.
- Operational runbooks.

Central support access is optional and requires explicit client authorization.

## 7. Infrastructure Architecture

The following table describes the infrastructure direction, not a finalized deployment manifest.

| Infrastructure | Responsibility | Initial direction |
|---|---|---|
| PostgreSQL | Transactional persistence | Primary relational database |
| pgvector | Vector retrieval | Initial vector storage |
| Redis | Cache and temporary state | Optional runtime support |
| Object storage | Documents and artifacts | S3-compatible or Azure Blob |
| WORM storage | Immutable audit evidence | Preserve V36 security baseline |
| Event Bus | Business and integration events | Broker abstraction |
| Task Queue | Background task execution | Celery candidate from V36 |
| OTel backend | Telemetry storage and analysis | OpenTelemetry-compatible |
| Secret Provider | Secret management | Docker Secrets / Azure Key Vault |
| Sandbox Runtime | Isolated plugin execution | Separate execution boundary |

**Important distinction:** The Event Bus and task queue are separate logical capabilities. Celery may execute background tasks, but it does not automatically replace the business Event Bus.

The exact broker and workflow technology choices remain subject to technical specification.

## 8. Security Architecture and Trust Boundaries

### 8.1 Trust Boundaries

The architecture distinguishes the following boundaries:

1. User and external client boundary.
2. API and MCP access boundary.
3. Agent execution boundary.
4. Tool authorization boundary.
5. Connector and plugin execution boundary.
6. Enterprise information system boundary.
7. LLM provider boundary.
8. Data storage and audit boundary.

External agents are untrusted by default.

### 8.2 Tool Execution Security Flow

```mermaid
sequenceDiagram
    participant U as User / External Agent
    participant G as API / MCP Gateway
    participant R as Agent Runtime
    participant T as Tool Security Gateway
    participant P as Policy Engine
    participant H as Approval Manager
    participant C as Connector
    participant S as Enterprise System
    participant A as Audit

    U->>G: Request operation
    G->>R: Authenticated execution context
    R->>T: Request tool execution
    T->>P: Evaluate authorization
    P-->>T: Allow / Deny

    alt Write operation
        T->>H: Request approval for exact parameters
        H-->>U: Approval request
        U->>H: Approve or reject
        H-->>T: Approval decision
    end

    T->>P: Re-authorize before execution
    P-->>T: Final authorization

    alt Authorized
        T->>C: Execute approved operation
        C->>S: Enterprise system request
        S-->>C: Result
        C-->>T: Execution result
    else Denied
        T-->>R: Execution rejected
    end

    T->>A: Record decision and execution evidence
    T-->>R: Result
```

The approval must be bound to the exact operation and parameters. Any material parameter change invalidates the approval and requires a new approval process.

Authorization must be checked again immediately before execution.

### 8.3 Security Invariants

- Deny by default.
- Fail closed when authorization cannot be established.
- No self-granted agent permissions.
- No self-approval.
- No secrets in agent YAML or prompts.
- No direct tool execution bypassing the gateway.
- No plugin code loaded into the FastAPI process.
- No unauthorized document passages sent to an LLM.
- No cross-client data access.
- Security revocations take effect immediately.
- Audit evidence must be protected against unauthorized modification.

## 9. Main Runtime Flows

### 9.1 Copilot-Driven Execution

1. Developer works in VS Code or Visual Studio.
2. Copilot requests an Agent Fabric MCP capability.
3. MCP Gateway authenticates and validates the request.
4. Tool Security Gateway evaluates permissions.
5. Approval is requested if the operation is a write.
6. The connector executes the approved operation.
7. Agent Fabric returns the result and records trace/audit evidence.

Copilot remains responsible for its internal reasoning. Agent Fabric governs only the capabilities and execution paths it exposes.

### 9.2 Platform-Driven Agent Execution

1. User or event starts an approved agent/workflow.
2. Runtime loads the released definition.
3. Policies and budgets are evaluated.
4. Agent executes using the configured LLM provider.
5. Tool requests pass through the Tool Security Gateway.
6. Human approvals are requested when required.
7. Results and execution evidence are persisted.

### 9.3 Human Approval

1. Agent proposes a write operation.
2. Gateway evaluates the requested operation.
3. Approval request is created with exact parameters.
4. Authorized approver reviews the request.
5. Approval decision is recorded.
6. Gateway re-evaluates authorization.
7. The exact approved action is executed.
8. Evidence is recorded.

### 9.4 SI Question with RAG

1. User submits a question through the portal.
2. IAM context and authorization scope are established.
3. Knowledge services retrieve relevant documents.
4. Document-level access controls filter results.
5. Authorized passages are ranked and sent to the LLM.
6. The answer includes citations and provenance.
7. Execution metadata is traced.

### 9.5 Event-Driven Pipeline Recovery

1. A data pipeline failure generates an event.
2. Event adapter validates and correlates the event.
3. A governed workflow is triggered.
4. Agent diagnoses the failure using authorized information.
5. Agent proposes a recovery operation.
6. Human approval is requested.
7. Tool Gateway executes the approved operation.
8. Pipeline status and execution cost are recorded.

## 10. Deployment and Tenancy

### 10.1 Progressive Deployment

| Stage | Deployment |
|---|---|
| Demo | Local Docker Compose |
| MVP | Autonomous installation in the first client environment |
| Industrialization | HA, DR, scalable workers, operational tooling and optional federation |

### 10.2 Deployment Profiles

The architecture supports two principal profiles.

**Logical isolation**

- Shared platform deployment.
- Tenant-aware authorization.
- Database isolation controls.
- PostgreSQL Row-Level Security where applicable.
- Client-specific configuration and policies.

**Physical isolation**

- Dedicated Customer Plane.
- Dedicated database and infrastructure where required.
- Client-controlled secrets and integrations.
- Independent operational lifecycle.

The deployment profile is selected according to client security, regulatory, operational and cost requirements.

The precise mapping between logical isolation, database isolation and physical deployment remains an implementation specification.

### 10.3 Application Topology

The initial application topology is a modular monolith with explicit module boundaries.

Workers may be deployed independently for background and workflow execution.

Microservices should be extracted only when justified by scalability, isolation, availability or independent lifecycle requirements.

## 11. Technology Direction

The following table separates architectural direction from technology candidates.

| Capability | Architecture direction | Initial candidate / status |
|---|---|---|
| Backend | Python API platform | FastAPI |
| Application architecture | Modular monolith | Validated direction |
| Workflow | Engine abstraction | LangGraph candidate; confirm final boundary |
| Background tasks | Distributed task execution | Celery from V36 baseline |
| Business events | Event Bus abstraction | Broker selection open |
| Database | Relational transactional foundation | PostgreSQL |
| Vector retrieval | Hybrid lexical/vector | pgvector initially |
| Cache | Distributed cache | Redis |
| Identity | Federated IAM | Entra ID first |
| Authorization | RBAC + ABAC + Policy-as-Code | OPA candidate |
| Secrets | External secret provider | Azure Key Vault / Docker Secrets |
| LLM | Central gateway and adapters | Azure OpenAI / Ollama |
| Observability | OpenTelemetry | OTel-compatible backend |
| Audit | Immutable evidence | Azure Blob WORM from V36 baseline |
| Plugin isolation | Separate execution runtime | Implementation to specify |

No technology candidate should be interpreted as a finalized implementation choice unless explicitly validated in the corresponding technical specification or ADR.

## 12. Non-Functional Requirements

| Requirement | Initial target | Status |
|---|---|---|
| Concurrent users | 50 | Initial target |
| Direct platform response | Less than 3 seconds, excluding LLM | Initial target |
| Platform availability | 99.5% | Target to validate |
| RPO | TBD | Open |
| RTO | TBD | Open |
| Security | Least privilege and deny-by-default | Architectural invariant |
| Tenant isolation | Logical or physical according to deployment | Architectural direction |
| Traceability | End-to-end execution correlation | Required |
| Audit integrity | Protected immutable evidence | Required |
| Scalability | Independently scalable workers | Required direction |

The 99.5% platform target must be reconciled with service-specific availability targets already present in the V36 baseline.

## 13. Architecture Risks and Open Specifications

The following points require detailed technical specifications.

| ID | Topic | Required clarification |
|---|---|---|
| OTS-01 | Tenant isolation | Exact logical and physical isolation profiles |
| OTS-02 | Workflow engine | LangGraph adapter responsibilities and durable execution model |
| OTS-03 | Event infrastructure | Event Bus, Celery and broker responsibilities |
| OTS-04 | Persistence | Database topology, audit WORM and retention |
| OTS-05 | Availability | Platform and component SLOs, RPO and RTO |
| OTS-06 | Plugin isolation | Sandbox technology, communication and lifecycle |
| OTS-07 | A2A | Interoperability scope and security contract |
| OTS-08 | Identity propagation | User, agent and technical identity propagation |
| OTS-09 | LLM governance | Provider routing, residency, budgets and data policies |
| OTS-10 | Operations | Upgrade, backup, restore and support procedures |

Additional first-client validation is required for:

- Copilot MCP availability and enterprise policy.
- Copilot licensing and supported IDE versions.
- First pipeline and DWH integration.
- On-premises connectivity.
- Approval notifications and escalation.
- Cost attribution boundaries.
- Business test cases and evaluation datasets.

## 14. Traceability to Architecture Decisions

This architecture is based on the 47 validated decisions.

| Decision range | Architecture areas |
|---|---|
| D01–D05 | Platform role, execution modes, catalog and deployment |
| D06–D10 | Administration, authorization, HITL, events and workflows |
| D11–D14 | LLM, knowledge, integrations and AgentOps |
| D15–D20 | Release, scheduling, notifications, secrets, configuration and runtime security |
| D21–D27 | Gateways, HA/DR, plugins, data governance, evaluation, capabilities and lifecycle |
| D28–D37 | Multi-agent orchestration, interoperability, deployment kit, FinOps, sandbox, capacity, portal, PromptOps, runtime configuration and resilience |
| D38–D47 | Application topology, tenancy, persistence, RAG, IAM, events, security validation, contracts, i18n and operations |

The detailed decisions remain authoritative in:

`docs/00-overview/architecture-decision-records.md`

The reconciliation with the previous V36 baseline remains documented in:

`docs/00-overview/architecture-baseline-reconciliation.md`

## 15. Architecture Evolution

The implementation should follow progressive delivery.

**Phase 1 — Demo**

- Local Docker deployment.
- Basic identity and agent catalog.
- One platform-driven workflow.
- One real integration.
- Tool authorization and approval.
- Basic traces and audit evidence.

**Phase 2 — First Client MVP**

- Entra ID integration.
- Azure and Azure DevOps/GitHub integration.
- Governed MCP exposure.
- Admin console.
- SI question portal.
- One real pipeline integration.
- Cost and execution visibility.

**Phase 3 — Industrialization**

- High availability and disaster recovery.
- Advanced evaluation and release lifecycle.
- Expanded connector ecosystem.
- Multi-agent orchestration.
- Advanced FinOps.
- Customer operations toolkit.
- Optional Control Plane federation.

---

**Architecture baseline statement**

Agent Fabric is a federated, modular and governed agent execution platform. Its Customer Plane is autonomous, its execution capabilities are controlled through centralized client-side governance, and every protected tool operation is subject to authorization, policy enforcement and auditable execution. The architecture supports both Copilot-driven and platform-driven execution without claiming control over external assistants' internal reasoning.
