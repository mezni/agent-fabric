# Agent Domain Model

## AgentDefinition

The `AgentDefinition` entity represents the logical identity of an agent across its versions. It is owned by a tenant and follows a strict lifecycle:

### Fields
- `id` (UUID): Unique identifier, generated on creation
- `tenant_id` (UUID): Mandatory tenant ownership identifier
- `name` (AgentName): Value object, trimmed and validated (max 150 chars, not empty)
- `slug` (AgentSlug): Value object, normalized to lowercase, trimmed, must match `[a-z0-9]([a-z0-9-]*[a-z0-9])?` pattern
- `description` (AgentDescription): Value object, trimmed, accepts empty strings, max 2,000 chars
- `status` (AgentStatus): Lifecycle status (DRAFT → ACTIVE → ARCHIVED)
- `created_at` (datetime): Timestamp of creation
- `updated_at` (datetime): Timestamp of last modification

### Lifecycle Behavior
- **DRAFT**: Editable configuration, not available for workflow selection
- **ACTIVE**: Available for workflow selection, published versions exist
- **ARCHIVED**: Unavailable for new executions, retained for historical records

### Status Transitions
- `DRAFT → ACTIVE` (publish): Allowed, creates new version
- `DRAFT → ARCHIVED`: Allowed
- `ACTIVE → ARCHIVED`: Allowed
- `Any status → DRAFT`: Allowed (resets to editable state)
- `ARCHIVED → Any`: Not allowed (archived agents are immutable)
- `DRAFT → DRAFT` via edits: Allowed (updates timestamp)

### EditPermissions
- Name/slug/description: Only allowed in DRAFT status
- After activation (ACTIVE): Edits rejected
- After archival (ARCHIVED): Edits rejected

### Equality & Hashing
- Two `AgentDefinition` instances are equal if they have the same `tenant_id`, `name`, `slug`, `description`, and `status`
- ID is NOT included in equality comparison (supports value-based equality)
- Hash is based on `tenant_id`, `name.value`, `slug.value`, `description.value`, `status.value`

## AgentStatus

```python
class AgentStatus(StrEnum):
    DRAFT = "draft"
    ACTIVE = "active"
    ARCHIVED = "archived"
```

### Lifecycle States
- **DRAFT** (`"draft"`): Editable, not available for workflow selection
- **ACTIVE** (`"active"`): Available for workflow selection
- **ARCHIVED** (`"archived"`): Unavailable for new executions, retained historically

## Value Objects

### AgentName
- Trims leading/trailing whitespace
- Rejects empty names (after trimming)
- Rejects names over 150 characters (after trimming)
- Immutable (frozen dataclass)
- Supports `len()` for character count
- Example: `AgentName("code-reviewer")` → `AgentName(value="code-reviewer")`

### AgentSlug
- Normalizes to lowercase
- Trims leading/trailing whitespace
- Accepts valid slugs: lowercase alphanumeric, hyphens, no leading/trailing hyphens
- Rejects invalid characters (only `[a-z0-9-]` allowed)
- Rejects leading/trailing hyphens
- Enforces maximum length (120 chars)
- Must match pattern: `^[a-z0-9]([a-z0-9-]*[a-z0-9])?$`
- Example: `AgentSlug("Code-Reviewer")` → `AgentSlug(value="code-reviewer")`

### AgentDescription
- Trims leading/trailing whitespace
- Accepts empty descriptions (zero-length is valid)
- Rejects descriptions over 2,000 characters (after trimming)
- Immutable (frozen dataclass)
- Example: `AgentDescription("Reviews code")` → `AgentDescription(value="Reviews code")`

### AgentCapability
- Normalizes to lowercase
- Accepts namespaced capabilities (e.g., `"github.pull_request.read"`)
- Accepts flat capabilities (e.g., `"read"`)
- Rejects invalid formats (must match `^[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*)*$`)
- Rejects empty strings
- Rejects strings starting with a number
- Enforces maximum length (200 chars)
- Immutable (frozen dataclass)
- Properties: `namespace` (str | None), `name` (str | None)
- Example: `AgentCapability("github.pull_request.read")` → `AgentCapability(value="github.pull_request.read")`

## Tenant Ownership

Every `AgentDefinition` must have a `tenant_id`. This enables:

- **Multi-tenancy**: Each tenant's agents are isolated
- **Access control**: Repository queries filter by `tenant_id`
- **Cross-tenant denial**: Users cannot access another tenant's definitions
- **Tenancy derived from context**: Tenant ID supplied by authenticated principal, not from definition

## Capability Requirements vs Authorization

### Capability Requirements (declared in AgentConfiguration)
- `capabilities.tools` declares what the agent **needs**
- Does **not** grant execution permission
- Example: `["github.pull_request.read"]` means the agent needs pull request reading capability

### Authorization (decided by Tool Execution Gateway)
- Actual permission to execute tools is granted independently
- The registry only declares requirements, not permissions
- Example: Having `github.pull_request.read` in capabilities does not grant access - that's decided by the gateway

### approval_required
- Declares which tool actions require explicit approval
- Does **not** automatically grant or deny permission
- Enforcement is by the execution runtime, not the registry

## Immutable Published-Version Design

### Key Principle
- Published versions of an agent are **immutable**
- Changes require creating a new `AgentVersion`
- Enables reproducibility: every version is permanently recorded

### Version Flow
1. **DRAFT**: Agent definition is editable
2. **Publish**: Transitions from DRAFT to ACTIVE, creates immutable `AgentVersion` v1
3. **ACTIVE**: Agent available for workflow selection
4. **Modify**: Creates new `AgentVersion` (v2, v3, etc.) - old versions retained
5. **Archive**: Transitions to ARCHIVED status, retained for historical records
6. **Never delete**: Published versions are never deleted when archiving

### Benefits
- **Reproducibility**: Exact agent behavior can be reproduced from a specific version
- **Audit trail**: Every change is tracked through version numbers
- **Safety**: Archived agents cannot be selected for new executions
- **Version control**: Natural versioning without complex migration scripts

## Documentation

- `docs/agents/agent-registry-overview.md` - Bounded context overview
- `docs/agents/agent-configuration-model.md` - Configuration model details
- `docs/agents/agent-domain-model.md` - This file (domain model)
- `docs/architecture-decisions/ADR-010-agent-registry-architecture.md` - Architecture decisions