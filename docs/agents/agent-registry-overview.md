# Agent Registry Overview

## Bounded Context

The Agent Registry is a bounded context within Agent Fabric that defines, validates, versions, stores, and manages agents independently of the workflow orchestration engine. It provides a stable application contract that can be consumed by any runtime (LangGraph, Semantic Kernel, or another).

## Objectives

The Agent Registry provides:

- **Agent definition management** - Create, update, and retrieve agent definitions
- **Configuration validation** - Pydantic v2-based schema validation
- **Agent versioning** - Immutable published versions with incremental numbering
- **Lifecycle management** - DRAFT → ACTIVE → ARCHIVED status flow
- **Tenant-scoped ownership** - Every agent is owned by a tenant
- **Runtime-independent specifications** - Pure Python domain model
- **Controlled references to LLM providers and tools** - Model references and tool requirements
- **Auditability of configuration changes** - Every modification is attributable

The registry does **not** execute agents. Execution belongs to a later runtime phase.

## Architecture

The architecture follows a modular monolith pattern with clear boundaries between layers:

```
┌─────────────────────────────────────────────────────────────────┐
│                          API Layer                              │
│  REST endpoints for: Create, Update, Publish, Archive, Retrieve │
├─────────────────────────────────────────────────────────────────┤
│                    Application Layer                            │
│  Services: publish, archive, status transitions, validation   │
├─────────────────────────────────────────────────────────────────┤
│                    Core Domain                                  │
│  Entities: AgentDefinition, AgentVersion                        │
│  Value Objects: AgentConfiguration, AgentModelReference,        │
│             AgentInputSchema, AgentOutputSchema,                │
│             AgentToolRequirement                                │
│  Enums: AgentStatus (DRAFT, ACTIVE, ARCHIVED)                   │
├─────────────────────────────────────────────────────────────────┤
│               Persistence Adapter                               │
│  PostgreSQL with SQLAlchemy ORM                                 │
├─────────────────────────────────────────────────────────────────┤
│               Definition Adapter                                │
│  YAML + JSON loading and serialization                           │
└─────────────────────────────────────────────────────────────────┘
│                         Runtime (future phase)                  │
│  Consumes validated, published agent versions                   │
└─────────────────────────────────────────────────────────────────┘
```

## Core Domain Model

### AgentDefinition
Represents the logical agent across its versions. Owned by a tenant.

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Unique identifier |
| `tenant_id` | UUID | Tenant ownership |
| `name` | str | Human-readable name |
| `slug` | str | URL-friendly identifier (unique per tenant) |
| `description` | str | Agent purpose description |
| `status` | AgentStatus | Lifecycle status |
| `created_at` | datetime | Creation timestamp |
| `updated_at` | datetime | Last update timestamp |

### AgentVersion
Immutable published version of an agent definition. Published versions cannot be modified.

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Unique identifier |
| `agent_id` | UUID | Parent AgentDefinition |
| `version` | int | Version number (1-based) |
| `configuration` | AgentConfiguration | Validated configuration at publish time |
| `created_at` | datetime | When published |
| `created_by` | UUID | Actor who published |

### AgentConfiguration
Validated behavioral configuration. Describes requirements, not permissions.

| Field | Type | Description |
|-------|------|-------------|
| `api_version` | str | "agent-fabric/v1" |
| `name` | str | Agent name |
| `description` | str | Description |
| `model` | AgentModelReference | LLM provider/model |
| `instructions` | dict | System instructions |
| `capabilities` | dict | Tool capabilities |
| `execution` | dict | max_iterations, timeout_seconds |
| `security` | dict | approval_required list |

### AgentStatus
```python
class AgentStatus(StrEnum):
    DRAFT = "draft"
    ACTIVE = "active"
    ARCHIVED = "archived"
```

### Lifecycle States

- **DRAFT**: Editable configuration, not available for workflow selection
- **ACTIVE**: Available for workflow selection, published versions exist
- **ARCHIVED**: Unavailable for new executions, retained for historical records

### Version Flow
- DRAFT agents can be published (creates new immutable AgentVersion)
- ACTIVE agents can be archived
- Published versions are never modified; changes require new version
- Archived agents cannot be selected for new executions

## Security Requirements

1. Agent definitions are tenant-owned - users cannot access another tenant's definitions
2. Published versions cannot be modified
3. Agent definitions cannot contain credentials
4. Agent definitions cannot grant themselves tool permissions
5. Tool authorization is performed independently by the Tool Execution Gateway
6. Archived agents cannot be selected for new executions
7. Execution history must reference the exact agent version
8. Every modification must be attributable to an authenticated actor
9. Configuration changes must be auditable

## API Contracts

The application layer defines these ports:

- `AgentDefinitionRepository` - CRUD for agent definitions
- `AgentVersionRepository` - CRUD for agent versions
- `AgentDefinitionValidator` - Validate definitions and configurations
- `AgentDefinitionLoader` - Load from YAML/JSON formats
- `AgentPublisher` - Publish and archive operations

## Configuration Format

Agent configurations use a YAML/JSON structure:

```yaml
api_version: agent-fabric/v1
agent:
  name: code-reviewer
  description: Reviews source code and identifies defects.
  slug: code-reviewer
  model:
    provider: openai
    model: configured-model
    temperature: 0.1
  instructions:
    system: |
      Review the provided source code.
      Identify correctness, security, and maintainability issues.
  capabilities:
    tools:
      - github.pull_request.read
      - github.repository.read
  execution:
    max_iterations: 10
    timeout_seconds: 300
  security:
    approval_required:
      - github.pull_request.write
```

## Tenant Isolation

Every agent definition carries a `tenant_id`. Repository queries automatically filter by tenant ID, ensuring cross-tenant access is denied. Tenant context is derived from authenticated principal.

## See Also

- `docs/agents/agent-configuration-model.md` - Detailed configuration model
- `docs/architecture-decisions/ADR-010-agent-registry-architecture.md` - Architecture decisions
- `docs/architecture/architecture-overview.md` - Overall architecture context