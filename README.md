# Agent Fabric

Agent Fabric is a governed agent execution platform.

## Technology baseline

- Frontend: React, TypeScript, Vite
- Backend: Python, FastAPI, Pydantic Settings
- Python dependency management: `uv`
- API prefix: `/api/v1`

## Repository layout

```text
agent-fabric/
├── frontend/       # React application
├── backend/        # FastAPI application
├── database/       # Migration and seed conventions
├── infrastructure/ # Local and deployment infrastructure
├── docs/           # Product, architecture and engineering docs
├── scripts/        # Developer scripts
└── tests/          # Cross-component tests
```

## Prerequisites

- Python 3.12+
- uv
- Node.js 22+
- npm

## Backend

```bash
cd backend
uv sync --all-groups
uv run uvicorn agent_fabric.main:app --reload
```

API documentation: http://127.0.0.1:8000/docs

Health probes: `/api/v1/health/live` and `/api/v1/health/ready`.

## Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173

The Vite development server proxies `/api` requests to the backend.

## Quality checks

Backend:

```bash
cd backend
uv run ruff check .
uv run pytest
```

Frontend:

```bash
cd frontend
npm run lint
npm run typecheck
npm run build
```

## Configuration

Copy `.env.example` to `.env` when local environment configuration is needed.
Never commit `.env`, credentials, tokens, certificates or production configuration.

## Engineering rules

- Keep domain and application logic independent of FastAPI and infrastructure adapters.
- Use Pydantic models at API boundaries.
- Use `uv` for Python dependency and environment management.
- Add tests with every implementation increment.
- Use Alembic for all schema changes once database integration is introduced.
- Do not add secrets to YAML agent definitions or source control.


## BUILD-06 — IAM and Authentication

See `README_BUILD_06.md` for OIDC configuration, migration, API usage and security boundaries.
