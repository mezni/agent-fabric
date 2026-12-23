# ADR-007: Health and Readiness Checks

- Status: Accepted
- Phase: 01.7

## Context

Agent Fabric requires operational endpoints for monitoring,
container orchestration, and deployment infrastructure.

Process availability and infrastructure availability are
different operational conditions.

## Decision

Implement two health endpoints.

### Liveness

GET /health

Confirms that the API process is running.

Does not check external dependencies.

### Readiness

GET /health/ready

Checks mandatory infrastructure dependencies:

- PostgreSQL
- RabbitMQ

Returns HTTP 200 when all mandatory dependencies are available.

Returns HTTP 503 when one or more mandatory dependencies
are unavailable.

Checks execute concurrently and have bounded timeouts.

Health responses do not expose credentials, connection strings,
or internal exception details.

## Consequences

- Monitoring can distinguish process failure from dependency failure.
- Load balancers can avoid routing traffic to unready instances.
- Container restarts are not triggered by temporary dependency outages.
- Infrastructure health checks can be extended as new mandatory
  dependencies are introduced.
