# ADR-004: Dependency Injection

- Status: Accepted
- Phase: 01.4

## Context

Agent Fabric requires a consistent way to provide infrastructure
and application dependencies to API endpoints and other components.

Dependencies must be replaceable for testing and future infrastructure
changes.

## Decision

Use FastAPI's native dependency injection for HTTP request dependencies.

Use explicit provider functions instead of introducing a third-party
dependency injection container.

The PostgreSQL adapter owns the SQLAlchemy engine and session factory.

The API dependency layer provides request-scoped database sessions.

Application services and repositories will receive their dependencies
through constructor injection.

## Consequences

- API endpoints do not instantiate infrastructure directly.
- Dependencies can be overridden in tests.
- Infrastructure implementations can be replaced.
- No additional DI framework is required.
- Transaction management will be centralized through the Unit of Work.
