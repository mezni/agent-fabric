# Agent Registry Persistence

## Tables

### agents

Stores the logical agent identity and lifecycle.

- One agent belongs to one tenant.
- Slugs are unique within a tenant.
- Status is DRAFT, ACTIVE or ARCHIVED.

### agent_drafts

Stores the editable configuration.

- At most one draft per agent.
- Revision increments on every successful update.
- Configuration is stored as JSONB.
- based_on_version identifies the version from which the draft originated.

### agent_versions

Stores published configuration snapshots.

- Version numbers are unique within an agent.
- Configuration is stored as JSONB.
- Checksum is SHA-256 of canonical JSON.
- Publisher and publication timestamp are recorded.
- Historical versions are retained.

## Tenant isolation

Every agent-owned table contains tenant_id.

Composite foreign keys ensure that a draft or version cannot reference
an agent belonging to a different tenant.

Application queries must still include tenant filters.
Database referential integrity does not replace application authorization.

## Version integrity

Published versions are immutable at the application level.

The application must never update or delete a published version.

A database trigger or restricted database role can provide additional
protection in a later hardening phase.

## Concurrency

The database enforces uniqueness of version numbers and drafts.

The application layer must additionally implement transactions and
optimistic concurrency for draft updates and publication.

## Deletion and retention

Archival is the supported lifecycle operation.

Physical deletion and historical retention are separate policies and
must not be implemented as ordinary agent CRUD operations.
