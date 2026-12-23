# ADR-010: Agent Registry Architecture

## Status
Proposed

## Date
2026-12-23

## Decision Owners
Architecture Group

## Context

Agent Fabric needs a dedicated Agent Registry bounded context that defines, validates, versions, stores, and manages agents independently of the workflow orchestration engine. The registry must remain orchestration-engine independent so that runtimes like LangGraph, Semantic Kernel, or another can consume agent definitions through a stable application contract.

## Decision

### 1. Registry Architecture: Modular Monolith
- **Choice**: Modular monolith with clear layer boundaries
- **Reason**: Simple deployment, clear boundaries between domain, application, and adapters
- **Alternatives**: Microservices (higher operational complexity), library-only (less clear boundaries)
- **Impact**: All agent registry components live in a single Python package with well-defined interfaces

### 2. Domain Model: Pure Python
- **Choice**: Pure Python dataclasses with Pydantic v2 for validation
- **Reason**: Runtime independence - no framework-specific dependencies in the core domain
- **Alternatives**: Django models, SQLAlchemy models directly in domain
- **Impact**: The core domain (`src/agent_fabric/core/agents/`) has zero framework dependencies

### 3. Configuration Format: YAML + JSON
- **Choice**: YAML for human readability, JSON for API compatibility
- **Reason**: Human-readable YAML for definitions, JSON for API serialization and PostgreSQL storage
- **Alternatives**: TOML (less common), proprietary format
- **Impact**: Definition adapters support both YAML and JSON loading

### 4. Validation: Pydantic v2 Adapter/Schema Layer
- **Choice**: Pydantic v2 for strong validation
- **Reason**: Type safety, serialization, and validation in one library
- **Alternatives**: Manual validation, Marshmallow
- **Impact**: Configuration and definition validation is declarative and testable

### 5. Persistence: PostgreSQL
- **Choice**: PostgreSQL with SQLAlchemy ORM
- **Reason**: Existing infrastructure, JSON support for configuration storage, mature ecosystem
- **Alternatives**: SQLite (development only), MongoDB (schema-less but different trade-offs)
- **Impact**: Persistence adapter in `src/agent_fabric/adapters/persistence/postgres/`

### 6. Versioning: Immutable Published Versions
- **Choice**: Published versions are immutable; changes require new version
- **Reason**: Reproducibility - every version is permanently recorded
- **Alternatives**: In-place modification, soft deletes only
- **Impact**: Every agent change creates a new AgentVersion; old versions retained

### 7. Agent Identity: UUID
- **Choice**: UUID for all entity identifiers
- **Reason**: Stable, globally unique identifiers
- **Alternatives**: Integer IDs, custom snowflake IDs
- **Impact**: AgentDefinition.id, AgentVersion.id, and configuration references all use UUIDs

### 8. Ownership: Mandatory Tenant ID
- **Choice**: Every agent definition must have a tenant_id
- **Reason**: Tenant isolation and data privacy
- **Alternatives**: Optional tenant_id, platform-only agents
- **Impact**: All repository queries filter by tenant_id; cross-tenant access denied

### 9. Runtime Integration: Application Port
- **Choice**: Application ports (interfaces) for runtime adaptation
- **Reason**: Replaceable engine - the registry doesn't assume LangGraph or Semantic Kernel
- **Alternatives**: Direct LangGraph/Semantic Kernel integration
- **Impact**: The `application/agents/ports/` layer defines contracts; implementations are separate

### 10. Secrets: Secret References Only
- **Choice**: Agent definitions reference secrets by name/identifier, never embed credentials
- **Reason**: Security - credentials never persist in agent definitions or audit logs
- **Alternatives**: Embedded credentials, environment variable references
- **Impact**: `AgentConfiguration` contains no credential fields; secrets are resolved at execution time

## Consequences

### Positive
- **Orchestration-engine independent**: Any runtime can consume the stable API contract
- **Reproducible**: Immutable versions enable exact reproduction of agent behavior
- **Tenantsafe**: Mandatory tenant_id enables multi-tenant isolation
- **Auditable**: Every modification is attributable to an authenticated actor
- **Clear lifecycle**: DRAFT → ACTIVE → ARCHIVED status flow is explicit
- **Schema-stable**: YAML + JSON format works for both human editors and API consumption
- **Security-first**: No credentials in definitions; tool permissions handled independently

### Negative
- **Learning curve**: New developers need to understand the domain model pattern
- **Version management**: More versions to track (but this is intentional for reproducibility)
- **No embedded credentials**: Requires secret-management integration at runtime

## Related Decisions

- ADR-009: Multi-tenancy isolation strategy (tenant_id enforcement, shared database)
- ADR-008: IAM architecture (authentication, authorization boundaries)
- ADR-004: Dependency injection pattern (application ports and adapters)
- ADR-006: Unit of work pattern (transaction management for agent operations)

## Migration Path

1. **Phase 1**: Domain model implementation (complete)
2. **Phase 2**: PostgreSQL persistence adapter (complete)
3. **Phase 3**: YAML/JSON definition adapters (complete)
4. **Phase 4**: API routes and schemas
5. **Phase 5**: Application services and validator implementations
6. **Phase 6**: Consumer integration (LangGraph, Semantic Kernel adapters)

## References

- Objectives: 02. Architecture - Agent Registry
- Domain model: 03. Core domain model
- Configuration: 04. Agent configuration
- Security: 08. Security requirements
- Ports: 06. Agent Registry ports