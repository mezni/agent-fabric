# ADR-006: Unit of Work

- Status: Accepted
- Phase: 01.6

## Context

Agent Fabric requires reliable transaction management across
multiple repositories.

Repositories must not independently commit database changes.

## Decision

Introduce a Unit of Work contract in the Core layer.

Implement it using SQLAlchemy in the PostgreSQL adapter.

The Unit of Work:

- Owns one SQLAlchemy session.
- Coordinates repositories sharing that session.
- Commits on successful completion.
- Rolls back when an exception occurs.
- Closes its session when the transaction finishes.

Application services explicitly manage transaction boundaries
using the asynchronous context manager.

FastAPI dependency injection provides the Unit of Work and
ensures session cleanup.

## Consequences

- Multiple repositories can participate in one transaction.
- Transaction management is centralized.
- Commit failures occur before the application service returns.
- Application services do not depend on SQLAlchemy.
- Background workers can reuse the same transaction pattern.
