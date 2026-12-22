# Agent Fabric — Build and Engineering Guide

**Document:** Build and Engineering Guide  
**Project:** Agent Fabric  
**Status:** Initial Engineering Baseline  
**Version:** 1.0

---

## 1. Purpose

This document defines the engineering standards and development conventions for building Agent Fabric.

It provides a common reference for:

- Repository organization.
- Backend and frontend development.
- Technology selection.
- Module architecture.
- Database access and migrations.
- API development.
- Security implementation.
- Testing and quality assurance.
- Local development environment.
- CI/CD foundations.
- Configuration and secrets management.

The objective is to establish a maintainable, secure and production-oriented engineering foundation.

## 2. Engineering Principles

All implementation work must follow these principles:

1. **Security by design:** security controls are implemented from the beginning.
2. **Modular architecture:** business capabilities are isolated behind clear module boundaries.
3. **Contract-first integration:** API and integration contracts are explicit and versioned.
4. **Testability:** business logic must be testable independently of infrastructure.
5. **Explicit authorization:** sensitive operations require backend authorization.
6. **Tenant isolation:** client context is enforced throughout the application.
7. **Observability:** important operations must be traceable.
8. **Configuration externalization:** environment-specific settings are not hardcoded.
9. **Reproducibility:** developers must be able to reproduce the local environment.
10. **Incremental delivery:** implement complete vertical capabilities rather than disconnected technical components.

## 3. Technology Stack

The following stack is the initial engineering baseline. Technology candidates inherited from the architecture decisions must be confirmed against implementation needs.

### 3.1 Frontend

| Technology | Responsibility |
|---|---|
| React | UI framework |
| TypeScript | Static typing |
| Vite | Development and build tooling |
| React Router | Application routing |
| TanStack Query | Server state and API interaction |
| Zod | Client-side schema validation |
| CSS framework / component library | UI styling and reusable components |

Frontend requirements:

- Use TypeScript.
- Separate pages, reusable components and API clients.
- Avoid embedding business authorization logic in the UI.
- Use centralized API error handling.
- Provide loading, empty, success and error states.
- Support responsive layouts.
- Keep authentication tokens out of application logs.
- Reuse shared UI components.

### 3.2 Backend

| Technology | Responsibility |
|---|---|
| Python | Backend language |
| FastAPI | HTTP API framework |
| Pydantic v2 | Request and response validation |
| SQLAlchemy 2.x | ORM and database access |
| Alembic | Database migrations |
| PostgreSQL | Transactional persistence |
| pytest | Automated testing |
| uv | Python dependency and environment management |

Backend requirements:

- Use Python type annotations.
- Use Pydantic schemas at API boundaries.
- Keep business rules in application/domain layers.
- Use SQLAlchemy repositories for persistence.
- Use dependency injection for infrastructure services.
- Avoid direct database access from API route handlers.
- Use asynchronous execution where it provides a measurable benefit.
- Centralize error handling and API response conventions.

### 3.3 Workflow and Execution Infrastructure

Initial technology candidates:

| Technology | Intended Responsibility |
|---|---|
| LangGraph | Initial agent orchestration candidate |
| Celery | Background task execution candidate |
| RabbitMQ | Message broker candidate |
| PostgreSQL | Transactional and workflow-related persistence |
| OpenTelemetry | Distributed tracing and telemetry |
| Redis | Cache and temporary coordination where required |

Important architectural constraints:

- Workflow orchestration must remain behind a platform-owned abstraction.
- Celery task execution must not be confused with the business Event Bus.
- Durable workflow state and recovery requirements must be addressed explicitly.
- A workflow engine must not bypass authorization, approval or audit services.
- The exact orchestration and worker technology choices must be validated before the corresponding implementation.

### 3.4 Security and Infrastructure

| Technology | Responsibility |
|---|---|
| Microsoft Entra ID | Initial enterprise identity provider |
| OAuth 2.0 / OpenID Connect | Authentication protocols |
| OPA | Policy evaluation candidate |
| Azure Key Vault | Production secret management candidate |
| Docker | Local and deployment packaging |
| OpenTelemetry | Observability instrumentation |

External services must be accessed through defined interfaces and adapters.

## 4. Repository Structure

The initial repository structure should be:

```text
agent-fabric/
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   ├── pages/
│   │   ├── components/
│   │   ├── features/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── types/
│   │   └── styles/
│   ├── public/
│   ├── package.json
│   └── vite.config.ts
│
├── backend/
│   ├── src/
│   │   └── agent_fabric/
│   │       ├── api/
│   │       ├── identity/
│   │       ├── organization/
│   │       ├── agents/
│   │       ├── workflows/
│   │       ├── tools/
│   │       ├── authorization/
│   │       ├── execution/
│   │       ├── approvals/
│   │       ├── audit/
│   │       ├── observability/
│   │       ├── finops/
│   │       └── shared/
│   │
│   ├── tests/
│   │   ├── unit/
│   │   ├── integration/
│   │   └── contract/
│   │
│   ├── pyproject.toml
│   └── alembic.ini
│
├── database/
│   ├── migrations/
│   ├── seeds/
│   └── README.md
│
├── infrastructure/
│   ├── docker/
│   ├── monitoring/
│   └── scripts/
│
├── docs/
│   ├── 00-overview/
│   ├── 01-product/
│   ├── 02-architecture/
│   ├── 03-engineering/
│   └── 04-build/
│
├── scripts/
│
├── tests/
│   └── e2e/
│
├── docker-compose.yml
├── .env.example
├── .gitignore
├── Makefile
└── README.md
```

This is a logical starting structure. Directories should be created when the corresponding capability is introduced.

Avoid creating empty packages and unnecessary abstractions simply to match the proposed tree.

## 5. Backend Architecture

### 5.1 Modular Monolith

The initial backend shall use a modular monolith architecture.

Each business capability has its own module and owns its business rules.

Modules communicate through explicit interfaces.

The architecture must allow selected modules to become independent services later if justified.

### 5.2 Standard Module Structure

Example:

```text
agents/
├── domain/
│   ├── entities.py
│   ├── enums.py
│   ├── exceptions.py
│   └── services.py
│
├── application/
│   ├── commands/
│   ├── queries/
│   └── use_cases/
│
├── infrastructure/
│   ├── models.py
│   ├── repositories.py
│   └── persistence.py
│
└── api/
    ├── routes.py
    └── schemas.py
```

Responsibilities:

**Domain**
- Business entities.
- Domain rules.
- Domain exceptions.
- Domain services.

**Application**
- Use cases.
- Command and query handling.
- Transaction orchestration.
- Application-level authorization coordination.

**Infrastructure**
- Database models.
- Repository implementations.
- External integrations.
- Infrastructure adapters.

**API**
- HTTP routes.
- Request and response schemas.
- API-level dependencies.
- Authentication context extraction.

### 5.3 Dependency Rules

The dependency direction should be:

```mermaid
flowchart TD
    API[API Layer] --> APP[Application Layer]
    APP --> DOMAIN[Domain Layer]
    INFRA[Infrastructure Layer] --> APP
    INFRA --> DOMAIN
    APP --> PORTS[Defined Interfaces]
    INFRA --> PORTS
```

Rules:

- Domain must not depend on FastAPI or SQLAlchemy.
- Application must not depend on concrete infrastructure implementations.
- API routes must not contain business logic.
- Infrastructure adapters implement application-defined interfaces.
- Cross-module dependencies must use explicit public interfaces.

## 6. Frontend Architecture

The frontend shall use a feature-oriented structure.

Example:

```text
src/
├── app/
│   ├── router.tsx
│   ├── providers.tsx
│   └── app-layout.tsx
│
├── features/
│   ├── agents/
│   ├── executions/
│   ├── approvals/
│   ├── tools/
│   ├── administration/
│   └── observability/
│
├── components/
│   ├── ui/
│   └── layout/
│
├── services/
│   ├── api-client.ts
│   └── auth-service.ts
│
├── hooks/
├── types/
└── styles/
```

Each feature should own its pages, components, API functions, hooks and types where practical.

Frontend rules:

- Do not duplicate backend business rules.
- Do not trust frontend permissions as authorization.
- Centralize API communication.
- Use typed request and response contracts.
- Keep feature components focused.
- Avoid unnecessary global state.
- Use server-state management for API data.
- Display errors without leaking sensitive backend details.

## 7. API Development Standards

### 7.1 REST API

The backend shall expose versioned REST APIs.

Initial prefix:

```text
/api/v1
```

Example resource endpoints:

```text
GET    /api/v1/agents
POST   /api/v1/agents
GET    /api/v1/agents/{agent_id}
PATCH  /api/v1/agents/{agent_id}

GET    /api/v1/executions
POST   /api/v1/executions
GET    /api/v1/executions/{execution_id}

GET    /api/v1/approvals
POST   /api/v1/approvals/{approval_id}/approve
POST   /api/v1/approvals/{approval_id}/reject
```

These are illustrative initial contracts, not a complete finalized API specification.

### 7.2 API Conventions

- Use plural resource names.
- Use UUID resource identifiers.
- Validate request payloads.
- Return appropriate HTTP status codes.
- Use consistent error structures.
- Implement pagination for collection endpoints.
- Apply authorization to every protected operation.
- Do not expose internal exception traces.
- Document endpoints through OpenAPI.
- Maintain backward compatibility within a supported API version.

### 7.3 Error Response

Initial error response convention:

```json
{
  "error": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "The requested resource was not found.",
    "correlation_id": "uuid"
  }
}
```

Error messages must not reveal internal secrets, database details or sensitive information.

## 8. Database Engineering

### 8.1 Database Access

Use SQLAlchemy 2.x for persistence.

Rules:

- Use explicit repository interfaces.
- Keep transaction boundaries in application services.
- Avoid database queries inside domain entities.
- Use eager loading deliberately.
- Avoid N+1 query patterns.
- Apply constraints at the database level where appropriate.
- Use parameterized queries.
- Never concatenate untrusted values into SQL.

### 8.2 Migrations

Use Alembic for schema migrations.

Every database schema change must have a migration.

Example:

```bash
cd backend

uv run alembic revision --autogenerate -m "add agent tables"
uv run alembic upgrade head
```

Migration requirements:

- Review autogenerated migrations before committing.
- Test migrations against a clean database.
- Test upgrade paths from the previous supported version.
- Avoid destructive changes without an explicit migration strategy.
- Do not modify historical migrations already deployed.

### 8.3 Tenant Isolation

The implementation must enforce tenant isolation at multiple levels:

- Application-level client context.
- Repository query constraints.
- Authorization checks.
- Database constraints.
- PostgreSQL RLS where applicable.

Never rely exclusively on a frontend-supplied client identifier.

## 9. Security Engineering Standards

Security is a mandatory implementation requirement.

### 9.1 Authentication

- Validate identity-provider tokens.
- Validate issuer, audience, signature and expiration.
- Resolve the authenticated user.
- Establish trusted client and team context.

### 9.2 Authorization

- Enforce deny-by-default.
- Use RBAC and ABAC.
- Evaluate applicable policies before protected operations.
- Distinguish user, agent and service identities.
- Re-evaluate authorization immediately before tool execution.
- Do not grant permissions through agent definitions.

### 9.3 Tool Execution

Every tool execution must follow this logical sequence:

```mermaid
flowchart TD
    A[Execution Request] --> B[Validate Input]
    B --> C[Resolve Identity and Context]
    C --> D[Evaluate Authorization]
    D --> E{Allowed?}
    E -->|No| F[Deny and Audit]
    E -->|Yes| G{Write Operation?}
    G -->|Yes| H[Request Human Approval]
    H --> I{Approved and Valid?}
    I -->|No| F
    I -->|Yes| J[Revalidate Authorization]
    G -->|No| J
    J --> K[Execute Tool]
    K --> L[Record Result and Audit]
```

The actual implementation must protect against approval replay, parameter tampering and authorization changes between approval and execution.

### 9.4 Secrets

- Store secrets in an approved secret provider.
- Use references in application configuration.
- Never commit secrets to Git.
- Never log secret values.
- Never include credentials in prompts or agent definitions.
- Apply least-privilege access to secret providers.

### 9.5 Security Testing

Mandatory tests include:

- Unauthorized access.
- Cross-client access.
- Privilege escalation.
- Invalid token handling.
- Approval replay.
- Approval parameter tampering.
- Tool permission bypass.
- Secret exposure.
- Input validation failures.

## 10. Testing Strategy

Testing must be implemented throughout the build.

### 10.1 Unit Tests

Validate isolated business logic.

Examples:

- Agent version validation.
- Workflow state transitions.
- Authorization rules.
- Approval lifecycle.
- Parameter hash validation.

### 10.2 Integration Tests

Validate interaction between modules and infrastructure.

Examples:

- Repository persistence.
- PostgreSQL transactions.
- Identity integration.
- Policy evaluation.
- Tool connector execution.
- Approval persistence.

### 10.3 Contract Tests

Validate API and integration contracts.

Examples:

- OpenAPI request/response compatibility.
- Connector input/output schemas.
- Event schemas.
- MCP tool contracts where applicable.

### 10.4 End-to-End Tests

Validate complete user journeys.

Primary MVP scenario:

1. Developer starts an execution.
2. Agent analyzes a failed pipeline.
3. Developer requests a rerun.
4. Approval is created.
5. Approver approves the operation.
6. Tool Security Gateway authorizes and executes the operation.
7. Execution result is recorded.
8. Trace and audit information are available.

### 10.5 Testing Tools

| Tool | Purpose |
|---|---|
| pytest | Backend unit and integration tests |
| HTTPX | API testing |
| Testcontainers | Infrastructure integration tests |
| Vitest | Frontend unit tests |
| React Testing Library | Component tests |
| Playwright | End-to-end browser tests |

### 10.6 Quality Gates

A build increment must not be considered complete when:

- Mandatory tests fail.
- Critical security tests fail.
- Database migrations are invalid.
- API contracts are inconsistent.
- Static analysis reports unresolved critical findings.
- Required documentation is missing.

## 11. Local Development Environment

### 11.1 Docker Compose

The local environment should provide the infrastructure needed by the current implementation phase.

Initial candidates:

- PostgreSQL.
- RabbitMQ.
- Redis where required.
- Backend API.
- Frontend application.
- OpenTelemetry-compatible observability backend.

Infrastructure must be introduced incrementally.

Do not deploy services that are not required by the current build phase.

### 11.2 Environment Configuration

Use `.env.example` as the configuration template.

Example:

```dotenv
APP_ENV=development
APP_NAME=agent-fabric

DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/agent_fabric

REDIS_URL=redis://localhost:6379/0

RABBITMQ_URL=amqp://guest:guest@localhost:5672/

LOG_LEVEL=INFO
```

The example values are for local development only.

Real credentials must not be committed.

### 11.3 Backend Commands

Use `uv` for Python environment and dependency management.

Typical commands:

```bash
cd backend

uv sync
uv run uvicorn agent_fabric.main:app --reload
uv run pytest
uv run alembic upgrade head
```

### 11.4 Frontend Commands

```bash
cd frontend

npm install
npm run dev
npm run build
npm run test
```

The package manager and lockfile must be used consistently in the repository.

### 11.5 Development Workflow

A developer should be able to:

1. Clone the repository.
2. Configure local environment variables.
3. Start infrastructure dependencies.
4. Install backend dependencies using uv.
5. Install frontend dependencies.
6. Apply database migrations.
7. Start backend and frontend.
8. Execute automated tests.

The README must document the complete setup.

## 12. Logging and Observability

Use structured logging.

Every relevant operation should include available correlation fields:

- Correlation ID.
- Execution ID.
- Client ID.
- User ID.
- Agent ID.
- Workflow ID.
- Tool ID.

Use OpenTelemetry-compatible instrumentation.

Telemetry must not include:

- Passwords.
- Access tokens.
- Secret values.
- Unnecessary sensitive payloads.
- Unredacted confidential business data.

Technical traces and immutable audit evidence remain separate concerns.

## 13. Git and Branching Strategy

Use Git for all source code and documentation changes.

Suggested branch model:

```text
main
 ├── feature/BUILD-001-project-foundation
 ├── feature/BUILD-002-identity
 ├── feature/BUILD-003-domain-model
 └── fix/BUILD-004-authorization
```

Rules:

- Keep commits focused.
- Use meaningful commit messages.
- Do not commit secrets or generated temporary files.
- Include tests with implementation changes.
- Review changes before merging.
- Protect the main branch.
- Use pull requests for integration.

Suggested commit convention:

```text
<type>(<scope>): <description>
```

Examples:

```text
feat(identity): implement user authentication
feat(agents): add agent registry
feat(execution): implement execution lifecycle
fix(authorization): prevent cross-client access
test(approvals): add approval replay tests
docs(engineering): define development conventions
```

## 14. CI/CD Foundation

The initial CI pipeline should perform:

1. Dependency installation.
2. Formatting checks.
3. Static analysis.
4. Backend unit tests.
5. Frontend tests.
6. API and contract validation.
7. Security scanning.
8. Build verification.
9. Container image build.

Production deployment must require the applicable quality and security gates.

Agent publication must also require the separate agent evaluation gates defined by the architecture.

## 15. Definition of Done

A build increment is complete only when:

- Functional requirements are implemented.
- Business rules are enforced by the backend.
- Authorization is applied where required.
- Unit tests pass.
- Relevant integration tests pass.
- Security tests pass.
- API contracts are documented.
- Database migrations are included when needed.
- Logging and tracing are implemented where applicable.
- No secrets are committed.
- Error handling is implemented.
- Documentation is updated.
- The change is reviewable and committed.

A frontend-only implementation of a protected capability is not considered complete.

## 16. Build Execution Guidelines

Implementation should follow incremental vertical slices.

Recommended order:

1. Repository and development foundation.
2. Authentication and organization context.
3. Core domain and database persistence.
4. Agent registry and versioning.
5. Workflow and execution foundation.
6. Tool registry and controlled execution.
7. Authorization and policy enforcement.
8. Human approval.
9. Audit and observability.
10. Initial enterprise integration.
11. Administration interface.
12. End-to-end MVP validation.

The exact sequencing may be adjusted to minimize dependencies, but security foundations must precede sensitive execution capabilities.

## 17. Engineering Constraints

The following constraints must remain valid throughout implementation:

- Agents cannot grant themselves permissions.
- Tools cannot bypass the Tool Security Gateway.
- Write operations require valid approval.
- Approval cannot replace authorization.
- Client isolation must be enforced in the backend.
- Published agent and workflow versions are immutable.
- Secrets are externalized.
- External agents are untrusted by default.
- Audit records are protected.
- Configuration and policy versions are traceable.
- Workflow orchestration cannot bypass platform governance.

## 18. Open Engineering Decisions

The following items require validation during the relevant build increments:

1. Final frontend component library.
2. Exact FastAPI application structure.
3. Synchronous versus asynchronous SQLAlchemy usage by module.
4. Workflow engine implementation and durable execution strategy.
5. Celery and business Event Bus responsibilities.
6. OPA deployment and policy distribution model.
7. PostgreSQL RLS implementation.
8. Audit evidence storage implementation.
9. Observability backend selection.
10. CI/CD provider and deployment target.
11. Connector isolation and execution model.
12. Final API error and pagination conventions.

These open decisions must be resolved before they become implementation dependencies.

---

**End of Document**
