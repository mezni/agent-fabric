
# Agent Fabric

Enterprise Agent Execution Platform.

Agent Fabric provides a secure, provider-independent platform
for defining, orchestrating, executing and monitoring AI agents
and agentic workflows.

## Technology Stack

- Python 3.12+
- FastAPI
- uv
- React + TypeScript + Vite
- PostgreSQL
- RabbitMQ
- Docker Compose

## Getting Started

### Install dependencies

```bash
uv sync
```

### Configure environment

```bash
cp .env.example .env
```

### Start infrastructure

```bash
make infra-up
```

### Start backend

```bash
uv run uvicorn agent_fabric.main:app --reload
```

### Start frontend

```bash
cd web
npm run dev
```

### Run tests

```bash
make test
```

## Documentation

See the `docs/` directory for architecture,
deployment and implementation planning.

## Project Status

Phase 00 - Project Foundation.

