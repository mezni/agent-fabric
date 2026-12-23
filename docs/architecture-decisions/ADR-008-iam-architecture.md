# ADR-008: Identity and Access Management Architecture

- Status: Accepted
- Phase: 02.1

## Context

Agent Fabric requires centralized identity management,
authentication, authorization, and security auditing.

It must support local authentication and enterprise
identity providers without coupling the Core to a specific
provider.

## Decision

Introduce IAM as a dedicated bounded context.

Separate authentication, identity management, and authorization.

Use provider-independent identity-provider contracts.

Use RBAC as the initial authorization model.

Support human and service identities.

Use issuer and subject as the external identity key.

Support platform-scoped and tenant-scoped role assignments.

Keep tool-specific authorization in the Tool Execution Gateway.

## Security Principles

- Deny by default.
- Least privilege.
- Strong password hashing.
- Validate token issuer, audience, signature, and expiration.
- Enforce tenant isolation.
- Audit security-sensitive operations.
- Never expose credentials or secrets in logs.

## Consequences

- Identity providers can be replaced through adapters.
- Authorization is centralized.
- IAM is independent of the API framework and database technology.
- Tenant isolation can be implemented without redesigning IAM.
- Tool authorization remains a separate security boundary.
