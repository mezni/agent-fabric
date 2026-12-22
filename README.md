
# Agent Fabric

Agent Fabric is an enterprise agent execution platform designed to
build, govern, orchestrate, execute, and observe AI agents and workflows.

## Architecture

The platform is organized around:

- FastAPI backend and modular application domains.
- React frontend applications.
- Celery workers and LangGraph execution runtime.
- PostgreSQL for persistent application state.
- RabbitMQ for asynchronous messaging.
- RustFS for local S3-compatible object storage.
- Centralized LLM, Tool Execution, and Secure Retrieval Gateways.
- Policy-based authorization and security governance.
- OpenTelemetry-based observability.

## Repository Structure

- `frontend/`: user interfaces.
- `backend/`: API and business modules.
- `workers/`: asynchronous execution workers.
- `plugin-runtime/`: isolated plugin execution.
- `database/`: schemas and migrations.
- `contracts/`: shared technical contracts.
- `policies/`: security and governance policies.
- `templates/`: reusable platform templates.
- `infrastructure/`: local and cloud infrastructure.
- `tests/`: automated tests.
- `docs/`: technical and operational documentation.

## Development

Python dependency and environment management use `uv`.

The local development environment will be provided through Docker Compose.

See the development documentation for setup and execution instructions.

