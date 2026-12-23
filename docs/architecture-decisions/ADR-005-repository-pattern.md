# ADR-005: Repository Pattern

- Status: Accepted
- Phase: 01.5

## Context

Application services must not depend directly on SQLAlchemy,
PostgreSQL, or persistence-specific query implementations.

Agent Fabric needs a replaceable persistence abstraction that
supports unit testing and future infrastructure changes.

## Decision

Introduce a generic Repository protocol in the Core layer.

Implement the protocol using SQLAlchemy in the PostgreSQL
adapter layer.

The generic repository supports:

- get_by_id
- add
- delete
- list with pagination

Concrete repositories may introduce domain-specific queries.

Repository implementations must not commit transactions.
Transaction ownership belongs to the Unit of Work.

FastAPI dependency providers assemble repository implementations
using request-scoped database sessions.

## Consequences

- Application logic depends on repository contracts.
- PostgreSQL implementation details remain in adapters.
- Repository implementations can be replaced.
- Unit tests can use mock repositories.
- Transaction management remains centralized.
- Domain-specific persistence queries remain in concrete repositories.
