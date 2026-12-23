# Agent Fabric Architecture Overview

## Bounded Contexts

Agent Fabric is organized into several bounded contexts, each with a specific responsibility and well-defined boundaries. The **Agent Registry** is one of the core bounded contexts.

### Agent Registry Bounded Context

The **Agent Registry** bounded context is responsible for:

- **Agent definition management**: Define, update, and retrieve agent logical identities.
- **Configuration validation**: Validate agent configurations against a stable schema.
- **Agent versioning**: Manage immutable published versions of agents.
- **Lifecycle management**: Support status transitions (DRAFT → ACTIVE → ARCHIVED).
- **Tenant-scoped ownership**: Every agent is owned by a tenant; cross-tenant access is denied.
- **Runtime-independent specifications**: Provide specifications consumable by any orchestration runtime.
- **Controlled references**: LLM provider/model and tool references are declared but not granted.
- **Auditability**: Every configuration change is attributable to an authenticated actor.

The Agent Registry is **orchestration-engine independent**. LangGraph, Semantic Kernel, or any other runtime can consume agent definitions through the stable application contract defined in the application layer.

## High-Level Architecture

The platform follows Hexagonal Architecture (Ports and Adapters) with the following layers:

```
┌──────────────────────────────────────────────────────────────┐
│                    Agent Runtime (future)                    │
│  Consumes validated, published agent versions                │
├──────────────────────────────────────────────────────────────┤
│                    Application Layer                         │
│  Create · Update · Publish · Archive · Retrieve              │
│  Defines application ports (interfaces) for                │
│  repository, validator, loader, and publisher contracts.   │
├──────────────────────────────────────────────────────────────┤
│                      Core Domain                             │
│  Pure Python domain model:                                   │
│  - AgentDefinition, AgentVersion, AgentConfiguration        │
│  - AgentModelReference, AgentToolRequirement,                │
│  - AgentInputSchema, AgentOutputSchema, AgentStatus         │
│  No dependencies on PostgreSQL, FastAPI, YAML, LangGraph,    │
│  or Semantic Kernel.                                        │
├──────────────────────────────────────────────────────────────┤
│               Persistence Adapter                            │
│  PostgreSQL (SQLAlchemy ORM)                                 │
│  Implements application ports through repository adapters.   │
├──────────────────────────────────────────────────────────────┤
│               Definition Adapter                             │
│  YAML / JSON loading and parsing                             │
│  Converts human-readable formats to domain entities.         │
└──────────────────────────────────────────────────────────────┘
```

## Other Bounded Contexts

| Context | Responsibility |
|---------|---------------|
| **Control Plane** | API gateway, request validation, authentication, authorization |
| **Execution Plane** | Workflow orchestration, agent execution, task scheduling |
| **Agent Registry** | Definition management, versioning, configuration, lifecycle |
| **Workflow Orchestrator** | LangGraph/Semantic Kernel integration, execution planning |
| **LLM Gateway** | Provider abstraction, model routing, credential resolution |
| **Tool Execution Gateway** | Tool authorization, capability enforcement, secret resolution |
| **Identity and Policy Services** | Authentication, authorization, tenant context, audit |
| **Observability and Audit** | Tracing, metrics, logging, audit trail, compliance |

## Dependency Structure

The dependency rule is: **inner layers depend on nothing outside their boundary**.

```
         depends on                   depends on
         ---------------------->     --------------------->
                                     Core Domain (Pure Python)
                                     
         Application Layer              Core Domain
         (ports/interfaces)             (no external deps)
         
         Adapters (PostgreSQL, YAML/JSON)
         implement application ports
         
         API Layer consumes application services
```

## Key Decisions (ADRs)

| ADR | Title | Status |
|-----|-------|--------|
| ADR-004 | Dependency Injection | Accepted |
| ADR-005 | Repository Pattern | Accepted |
| ADR-006 | Unit of Work Pattern | Accepted |
| ADR-007 | Health Readiness | Accepted |
| ADR-008 | IAM Architecture | Accepted |
| ADR-009 | Multi-tenancy Isolation Strategy | Accepted |
| ADR-010 | Agent Registry Architecture | Proposed |

## Documentation References

- [Agent Registry Overview](docs/agents/agent-registry-overview.md)
- [Agent Configuration Model](docs/agents/agent-configuration-model.md)
- [Agent Registry Architecture ADR](docs/architecture-decisions/ADR-010-agent-registry-architecture.md)
- [Multi-tenancy Isolation Strategy](docs/architecture-decisions/ADR-009-multi-tenancy-isolation-strategy.md)
- [IAM Architecture](docs/architecture-decisions/ADR-008-iam-architecture.md)