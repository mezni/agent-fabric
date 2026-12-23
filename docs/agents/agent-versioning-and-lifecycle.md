# Agent Versioning and Lifecycle

## 1. Purpose

Agent Fabric maintains immutable published agent configurations.
Every execution must reference a specific published version.

## 2. Domain objects

### AgentDefinition

Represents the logical agent.

- Stable UUID.
- Tenant ownership.
- Stable slug.
- Lifecycle status.
- Created and updated timestamps.

### AgentDraft

Represents the editable configuration for the next publication.

- Agent ID and tenant ID.
- Configuration JSON.
- Base published version.
- Draft revision.
- Last update actor and timestamp.

### AgentVersion

Represents an immutable published snapshot.

- Agent ID and tenant ID.
- Sequential version number.
- Canonical configuration JSON.
- SHA-256 checksum.
- Publisher identity.
- Publication timestamp.

## 3. Lifecycle

| Status | Can edit draft | Can publish | Can execute |
|---|---:|---:|---:|
| DRAFT | Yes | Yes | No |
| ACTIVE | Yes | Yes | Yes |
| ARCHIVED | No | No | No |

An active agent can have a new draft while its current published version
remains available for execution.

## 4. Publication rules

1. Validate the complete configuration before publication.
2. Create a canonical JSON snapshot.
3. Calculate its SHA-256 checksum.
4. Assign the next sequential version number.
5. Preserve the previous published version.
6. Update the agent's active version reference.
7. Record the publisher and publication timestamp.
8. Do not publish archived agents.

## 5. Execution rules

An execution must reference:

- Tenant ID.
- Agent ID.
- Published version ID.
- Published version number.

Never resolve an execution against a mutable draft.

The runtime must load the exact published version, not simply the latest
configuration.

## 6. Concurrency

The persistence implementation must prevent:

- Two concurrent publications receiving the same version number.
- Two concurrent updates overwriting each other's draft revisions.
- Publishing a stale draft after a newer revision has been saved.
- Cross-tenant version access.

These guarantees will be enforced using database transactions,
constraints and optimistic concurrency controls.

## 7. Security

- Published versions cannot be edited or deleted through application APIs.
- Tenant ownership is checked on every operation.
- Publication requires application-level authorization.
- Tool permissions are never granted by publication.
- Historical configurations must not contain secret values.
- Publication and archival operations must be auditable.
