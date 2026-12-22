# Agent Fabric — Architecture Security Model

**Document:** Architecture Security Model  
**Path:** `docs/00-overview/architecture-security-model.md`  
**Status:** Proposed Security Architecture Baseline  
**Version:** 1.0

---

## 1. Purpose

This document defines the security architecture of Agent Fabric.

It establishes the security model governing:

- Human and machine identities.
- Authentication and authorization.
- Agent execution.
- Tool access.
- Human approvals.
- Enterprise integrations.
- LLM interactions.
- Knowledge retrieval.
- Plugin isolation.
- Secrets management.
- Audit and security monitoring.

The security model applies to all execution modes:

1. Platform-driven agents.
2. Workflow-driven agents.
3. Copilot-driven interactions through MCP.
4. External agents interacting through supported interfaces.
5. Scheduled and event-driven executions.

The fundamental principle is:

**An agent may request a capability, but it cannot authorize itself to use that capability.**

## 2. Security Principles

| Principle | Application |
|---|---|
| Zero Trust | Never trust a request based only on its origin or previous authentication. |
| Least Privilege | Grant only the minimum permissions required. |
| Default Deny | Reject operations unless explicitly authorized. |
| Separation of Duties | Separate request, approval and execution responsibilities. |
| Defense in Depth | Apply security controls at multiple boundaries. |
| Identity Separation | Distinguish users, agents and technical identities. |
| Explicit Trust Boundaries | Treat external systems and agents as untrusted. |
| Policy Enforcement | Enforce authorization independently of LLM decisions. |
| Auditability | Preserve evidence for security-relevant operations. |
| Data Minimization | Expose only the information required for each operation. |

## 3. Security Architecture Overview

```mermaid
flowchart TB
    User["Human User"]
    External["External Agent / Copilot"]
    IAM["Enterprise IAM"]

    subgraph ACCESS["Access Boundary"]
        API["API Gateway"]
        MCP["MCP Gateway"]
        BFF["Portal BFF"]
        Auth["Authentication and Context Validation"]
    end

    subgraph GOVERNANCE["Security Governance"]
        PDP["Policy Decision Point"]
        Policy["Policy Store / OPA"]
        Approval["Approval Manager"]
        Identity["Identity and Permission Context"]
    end

    subgraph RUNTIME["Execution Boundary"]
        Agent["Agent Runtime"]
        Workflow["Workflow Engine"]
        ToolGW["Tool Security Gateway"]
        Guardrails["Input / Output Guardrails"]
    end

    subgraph INTEGRATION["Integration Boundary"]
        Connector["Connector Execution"]
        Sandbox["Isolated Plugin Runtime"]
        Secrets["Secret Provider"]
    end

    subgraph EXTERNAL["Enterprise Systems"]
        SI["Enterprise Applications"]
        DB["Databases / DWH"]
        LLM["LLM Providers"]
    end

    subgraph EVIDENCE["Security Evidence"]
        Audit["Immutable Audit Store"]
        Trace["Technical Observability"]
    end

    User --> API
    User --> BFF
    External --> MCP

    IAM --> Auth
    API --> Auth
    MCP --> Auth
    BFF --> Auth

    Auth --> Identity
    Identity --> PDP
    Policy --> PDP

    Auth --> Agent
    Auth --> Workflow

    Agent --> Guardrails
    Agent --> ToolGW
    Agent --> LLM

    ToolGW --> PDP
    ToolGW --> Approval
    ToolGW --> Connector
    Connector --> Sandbox
    Connector --> Secrets

    Connector --> SI
    Connector --> DB

    ToolGW --> Audit
    Agent --> Trace
    Workflow --> Trace
    Approval --> Audit
```

The diagram represents logical responsibilities. It does not require each security capability to run as a separate microservice.

## 4. Identity Architecture

### 4.1 Identity Categories

Agent Fabric distinguishes three primary identity types.

| Identity | Description | Example |
|---|---|---|
| User Identity | Represents a human user | Developer, administrator, approver |
| Agent Identity | Represents an executing agent | Pipeline diagnostic agent |
| Technical Identity | Represents a platform component or service | Connector worker, scheduler |

These identities must not be interchangeable.

### 4.2 User Identity

User authentication is delegated to the client's identity provider.

Initial MVP direction:

- Microsoft Entra ID.
- OIDC/OAuth2.
- SAML2 where required.
- Federated authentication.

The platform must validate:

- Token signature.
- Issuer.
- Audience.
- Expiration.
- Relevant scopes and claims.
- Tenant context.

Authentication establishes identity, not permission to perform every operation.

### 4.3 Agent Identity

An agent identity identifies an agent execution and its authorized capability context.

It must include sufficient information to establish:

- Agent identifier.
- Agent version.
- Client scope.
- Team scope where applicable.
- Execution identifier.
- Effective permissions.
- Associated user or trigger identity.

An agent definition cannot create or elevate its own identity privileges.

### 4.4 Technical Identity

Technical identities are used by platform components and connectors.

Examples:

- Workflow workers.
- Connector workers.
- Scheduler.
- Notification services.
- Background processing components.

Technical identities must use scoped credentials and explicit permissions.

### 4.5 Identity Propagation

Identity context must be propagated through the execution chain.

```mermaid
sequenceDiagram
    participant U as User
    participant IAM as Enterprise IAM
    participant API as API Gateway
    participant R as Agent Runtime
    participant T as Tool Gateway
    participant C as Connector

    U->>IAM: Authenticate
    IAM-->>U: Identity token
    U->>API: Request with token
    API->>IAM: Validate token
    IAM-->>API: Validated identity
    API->>R: Execution context
    R->>T: Tool request + context
    T->>T: Validate effective identity
    T->>C: Authorized operation context
    C->>C: Validate technical credentials
```

Identity propagation must not rely on untrusted client-supplied identity fields.

## 5. Authorization Architecture

### 5.1 Authorization Model

Agent Fabric uses a hybrid authorization model:

- RBAC — Role-Based Access Control.
- ABAC — Attribute-Based Access Control.
- Policy-as-Code — Centralized policy evaluation.

The architecture distinguishes:

**Authentication:** Who is making the request?

**Authorization:** Is this identity allowed to perform this operation on this resource under the current conditions?

### 5.2 Policy Enforcement Components

| Component | Responsibility |
|---|---|
| Policy Administration Point (PAP) | Manage policies and policy versions |
| Policy Decision Point (PDP) | Evaluate authorization decisions |
| Policy Enforcement Point (PEP) | Enforce decisions at protected boundaries |
| Policy Information Point (PIP) | Provide identity, resource and contextual attributes |

OPA is a candidate policy engine from the architecture baseline.

The architecture must preserve policy-engine abstraction where practical.

### 5.3 Authorization Attributes

Potential policy attributes include:

- User identity.
- User roles.
- Client identifier.
- Team identifier.
- Agent identifier.
- Agent version.
- Tool identifier.
- Operation.
- Resource classification.
- Environment.
- Execution context.
- Time and contextual restrictions.
- Approval state.

### 5.4 Authorization Rules

1. Authorization is evaluated server-side.
2. Missing or invalid context results in denial.
3. Agent definitions cannot grant permissions.
4. User permissions do not automatically imply agent permissions.
5. Technical identities have explicit scopes.
6. Policies are evaluated at protected execution boundaries.
7. Critical permissions are re-evaluated immediately before execution.
8. Revocations must not be overridden by cached approvals.

### 5.5 Authorization Decision

An authorization decision should contain:

- Decision: Permit or Deny.
- Policy identifier and version.
- Effective identity.
- Resource and operation.
- Relevant context reference.
- Reason code.
- Timestamp.
- Correlation identifier.

Sensitive attributes should not be unnecessarily exposed in application logs.

## 6. Agent and Tool Security

### 6.1 Agent Definition Is Not an Authorization Grant

An agent definition can declare capabilities it expects to use.

Example:

```yaml
agent:
  id: pipeline-diagnostic
  version: 1.0.0

  capabilities:
    - pipeline.read
    - pipeline.status

  execution:
    mode: governed

  security:
    approval_required_for:
      - pipeline.rerun
```

This definition describes requirements and expected behavior.

It does not grant permission.

Actual permissions are managed independently through governance policies and client authorization configuration.

### 6.2 Tool Security Gateway

All protected tool execution must pass through the Tool Security Gateway.

Responsibilities:

- Validate the requesting identity.
- Validate the agent execution context.
- Resolve the tool and operation.
- Validate parameters.
- Evaluate policy.
- Determine approval requirements.
- Verify approval evidence.
- Re-evaluate authorization.
- Invoke an approved connector.
- Record security evidence.

Direct connector invocation from an agent runtime is prohibited.

### 6.3 Tool Classification

Tools should be classified by risk.

| Classification | Example | Security treatment |
|---|---|---|
| Read | Retrieve pipeline status | Authorization required |
| Write | Update a work item | Authorization + HITL |
| Execute | Trigger pipeline rerun | Authorization + HITL |
| Administrative | Change access policies | Strong authorization and controlled approval |
| Sensitive data | Retrieve confidential records | Data classification and access checks |

Classification is an input to policy evaluation, not a replacement for it.

## 7. Human-in-the-Loop Security

### 7.1 Mandatory Approval Principle

All write operations require human approval.

This includes operations initiated by:

- Platform-driven agents.
- Workflow execution.
- MCP requests.
- External agents.
- Scheduled workflows.

### 7.2 Approval Requirements

An approval request must bind to:

- Client identifier.
- Requesting user.
- Agent identity and version.
- Execution identifier.
- Tool identifier.
- Operation.
- Exact parameters.
- Resource identifier.
- Risk classification.
- Expiration.
- Approval policy.

### 7.3 Approval Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Requested
    Requested --> Pending
    Pending --> Approved
    Pending --> Rejected
    Pending --> Expired
    Approved --> Revalidation
    Revalidation --> Executing
    Revalidation --> Denied
    Executing --> Completed
    Executing --> Failed
    Rejected --> [*]
    Expired --> [*]
    Denied --> [*]
    Completed --> [*]
    Failed --> [*]
```

### 7.4 Security Controls

- No self-approval.
- Approver must be authorized.
- Approval must be time-limited.
- Parameter changes invalidate approval.
- Approval cannot override revoked permissions.
- Execution-time authorization is mandatory.
- Approval evidence must be auditable.
- Delegation and escalation must follow configured policies.

## 8. MCP and External Agent Security

### 8.1 MCP Gateway

The MCP Gateway exposes governed capabilities to external assistants.

It must:

- Authenticate the calling client.
- Validate request context.
- Resolve the requested tool.
- Apply authorization policies.
- Validate input parameters.
- Enforce approval requirements.
- Route execution through the Tool Security Gateway.
- Record request and execution metadata.

### 8.2 External Agent Trust Model

External agents are untrusted by default.

The platform must not assume that an external agent:

- Uses safe prompts.
- Correctly interprets tool descriptions.
- Preserves user intent.
- Applies least privilege.
- Produces valid parameters.
- Respects client business rules.

Agent Fabric must enforce its security policies independently.

### 8.3 Copilot Security Boundary

GitHub Copilot remains the IDE assistant.

Agent Fabric governs the MCP capabilities it exposes, but cannot control:

- Copilot internal reasoning.
- Copilot-native tools outside Agent Fabric.
- Internal LLM provider calls.
- Data transmitted through unrelated Copilot integrations.

This boundary must be documented clearly for client security teams.

## 9. LLM Security

### 9.1 LLM Gateway Controls

All platform-controlled LLM requests must pass through the LLM Gateway.

Controls include:

- Provider allowlisting.
- Model allowlisting.
- Data classification checks.
- Token and context limits.
- Usage budgets.
- Request metadata.
- Provider-specific policies.
- Output validation.
- Model evaluation.

### 9.2 Prompt Injection Protection

Prompt injection must be treated as a security threat, not merely a prompt-quality problem.

Controls include:

- Treat retrieved documents as untrusted data.
- Treat external tool output as untrusted data.
- Separate trusted instructions from external content.
- Limit agent capabilities.
- Validate tool arguments.
- Apply deterministic authorization.
- Prevent prompts from overriding platform security policies.
- Test against adversarial scenarios.

An LLM response must never be considered an authorization decision.

### 9.3 Sensitive Information Protection

Before information is sent to an LLM:

1. Identify applicable data classification.
2. Evaluate provider policy.
3. Apply required minimization or masking.
4. Enforce residency restrictions.
5. Reject prohibited transmissions.
6. Record relevant request metadata.

Secrets must never be inserted into LLM context.

## 10. Knowledge and RAG Security

### 10.1 Retrieval Security

Knowledge retrieval must enforce authorization at document level.

Required flow:

1. Establish user and client context.
2. Retrieve candidate documents.
3. Apply authorization filters.
4. Exclude unauthorized content.
5. Rank authorized passages.
6. Construct the LLM context.
7. Generate an answer with citations.
8. Record provenance and execution metadata.

### 10.2 Security Requirements

- Document-level access controls.
- Tenant isolation.
- Classification-aware retrieval.
- Source provenance.
- Controlled ingestion.
- Secure document storage.
- Retention and deletion.
- Protection against malicious document instructions.

The LLM must not receive unauthorized passages even if it is expected to ignore them.

## 11. Plugin and Connector Security

### 11.1 Execution Isolation

Plugin code must not execute inside the FastAPI application process.

Plugins must execute in an isolated runtime.

### 11.2 Required Controls

- Separate process or container boundary.
- Explicit network permissions.
- Restricted filesystem access.
- CPU and memory limits.
- Execution timeouts.
- Controlled input/output contracts.
- Secret access through authorized references.
- Versioned artifacts.
- Runtime monitoring.
- Administrative installation approval.

### 11.3 Connector Security

Connectors must:

- Implement approved contracts.
- Declare supported operations.
- Use externalized secrets.
- Respect execution identity.
- Apply operation-specific authorization.
- Support timeouts and error handling.
- Produce traceable execution evidence.

## 12. Secrets Management

### 12.1 Secret Provider Abstraction

Agent Fabric must support external secret providers.

Candidates include:

- Azure Key Vault.
- Docker Secrets.
- Other approved enterprise secret-management services.

### 12.2 Rules

- No secrets in YAML.
- No secrets in source control.
- No secrets in logs.
- No secrets in prompts.
- No secrets in execution traces.
- No secrets in frontend configuration.
- Use secret references rather than secret values.
- Apply least-privilege access.
- Rotate credentials according to client policies.

### 12.3 Secret Access Flow

```mermaid
sequenceDiagram
    participant T as Tool Gateway
    participant C as Connector Runtime
    participant P as Secret Provider
    participant S as Enterprise System

    T->>C: Authorized operation
    C->>P: Resolve approved secret reference
    P-->>C: Credential
    C->>S: Authenticated operation
    S-->>C: Result
    C-->>T: Sanitized result
```

Credentials must remain within the authorized connector execution boundary and must not be returned to the agent.

## 13. Data Protection

### 13.1 Data Security Controls

- Encryption in transit.
- Encryption at rest.
- Tenant isolation.
- Data classification.
- Data minimization.
- Retention policies.
- Deletion workflows.
- Legal hold.
- Data lineage.
- Residency restrictions.

### 13.2 Sensitive Data Categories

Client-specific classifications should identify:

- Public information.
- Internal information.
- Confidential information.
- Restricted information.
- Regulated information.

The actual classification taxonomy must be defined with each client.

## 14. Audit and Security Monitoring

### 14.1 Security Audit Events

The platform must record relevant events, including:

- Authentication success and failure.
- Authorization decisions.
- Tool execution requests.
- Approval requests and decisions.
- Permission changes.
- Agent publication.
- Configuration changes.
- Connector installation.
- Secret access metadata.
- Security policy changes.
- Administrative operations.

### 14.2 Audit Architecture

Audit evidence is separate from technical traces.

The previous V36 baseline identifies Azure Blob WORM as the immutable audit storage direction.

The implementation must preserve the immutability requirement and define the exact storage and retention configuration.

### 14.3 Audit Event Fields

An audit event should include:

| Field | Purpose |
|---|---|
| Event ID | Unique event identifier |
| Timestamp | Event time |
| Client ID | Tenant context |
| Actor ID | User or service identity |
| Agent ID | Associated agent |
| Execution ID | Execution correlation |
| Operation | Security-relevant action |
| Resource | Target resource |
| Decision | Allow, deny, approve or reject |
| Policy Version | Applied policy reference |
| Result | Outcome |
| Correlation ID | End-to-end investigation |

Audit payloads must not contain unnecessary secrets or sensitive content.

## 15. Security Trust Boundaries

| Boundary | Threat | Main control |
|---|---|---|
| User → API | Token theft or unauthorized request | IAM and gateway validation |
| External agent → MCP | Malicious tool request | MCP authentication and policy enforcement |
| Runtime → Tool Gateway | Privilege escalation | Central authorization |
| Tool Gateway → Connector | Unauthorized operation | Approved connector contracts |
| Connector → Enterprise System | Credential abuse | Scoped credentials |
| Plugin → Host | Runtime compromise | Execution isolation |
| Runtime → LLM | Sensitive data leakage | LLM Gateway policies |
| Knowledge → LLM | Unauthorized document disclosure | Pre-context access enforcement |
| Tenant A → Tenant B | Cross-client access | Tenant isolation and RLS |
| Application → Audit Store | Evidence tampering | Immutable storage |

## 16. Security Validation Strategy

Security must be validated throughout the software lifecycle.

| Validation | Scope |
|---|---|
| Threat Modeling | Components, data flows and trust boundaries |
| SAST | Application source code |
| SCA | Dependencies and vulnerabilities |
| DAST | Exposed APIs and applications |
| IaC Scanning | Infrastructure definitions |
| Container Scanning | Images and runtime dependencies |
| Secrets Detection | Source code and configuration |
| API Security Testing | Authentication and authorization |
| MCP Security Testing | Tool exposure and request validation |
| Agent Security Evaluation | Prompt injection and unsafe behavior |
| Connector Security Testing | Credential and permission boundaries |
| Tenant Isolation Testing | Cross-client access |
| Penetration Testing | End-to-end security |

Critical security vulnerabilities must block release.

## 17. Security Operations

The platform must support:

- Security alerts.
- Incident investigation.
- Credential revocation.
- Policy updates.
- Agent suspension.
- Tool disablement.
- Connector disablement.
- Emergency execution shutdown.
- Secure evidence export.

Security kill switches must not depend on LLM cooperation.

A revoked tool or agent must become unavailable according to the platform's defined revocation propagation guarantees.

## 18. Security Responsibility Model

| Responsibility | Primary owner |
|---|---|
| Identity integration | IAM Architect |
| Authorization policies | Security Architect |
| Tool execution security | Platform Security Lead |
| Human approval | Governance Owner |
| LLM security | AI Security Lead |
| RAG and data access | Data Security Lead |
| Plugin isolation | Platform Engineering Lead |
| Secrets management | Infrastructure Security Lead |
| Audit integrity | Security / Compliance Owner |
| Client identity configuration | Client IAM Team |
| Client data classification | Client Data Governance Team |

The final named owners must be established during project governance setup.

## 19. Security Architecture Invariants

The following requirements are mandatory:

1. No protected operation executes without authorization.
2. Agent definitions cannot grant themselves permissions.
3. All write operations require human approval.
4. Approval is bound to exact operation parameters.
5. Authorization is re-evaluated before execution.
6. External agents are untrusted by default.
7. MCP and REST interfaces cannot bypass security controls.
8. Plugins do not execute inside the FastAPI process.
9. Secrets are never exposed to LLMs.
10. Unauthorized documents never enter LLM context.
11. Tenant isolation applies across the complete execution path.
12. Security-relevant actions produce protected audit evidence.
13. Critical security revocations cannot be overridden by cached approvals.
14. Security controls do not depend exclusively on LLM behavior.

## 20. Open Security Specifications

| ID | Topic | Required specification |
|---|---|---|
| SEC-S01 | IAM | Exact identity claims and propagation contracts |
| SEC-S02 | Authorization | OPA integration and policy deployment model |
| SEC-S03 | Approval | Exact parameter binding and approval integrity |
| SEC-S04 | Token security | Token lifetime, exchange and delegation |
| SEC-S05 | Plugin isolation | Sandbox technology and isolation guarantees |
| SEC-S06 | LLM protection | Classification and provider-specific restrictions |
| SEC-S07 | Audit | WORM configuration, retention and integrity |
| SEC-S08 | Tenant isolation | RLS, database topology and physical isolation |
| SEC-S09 | MCP | Client authentication and tool exposure policies |
| SEC-S10 | Incident response | Revocation, shutdown and recovery procedures |

## 21. Final Security Baseline

Agent Fabric applies security as an independent and deterministic governance layer around agent execution.

LLMs and agents may propose actions, but they cannot determine their own permissions.

Every protected operation is subject to identity validation, policy enforcement and, where applicable, human approval.

The Tool Security Gateway is the mandatory boundary between agent intelligence and enterprise capabilities.

This security model is a foundational platform requirement and must be implemented before enabling sensitive enterprise operations.
