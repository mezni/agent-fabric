# Agent Fabric Backend — BUILD-03

BUILD-03 introduces the asynchronous PostgreSQL persistence foundation.

## Database setup

The backend expects PostgreSQL to be available at the URL configured by
`AGENT_FABRIC_DATABASE_URL`. Copy `.env.example` to `.env` and adjust credentials.

Install dependencies and initialize migrations:

```bash
uv sync --all-groups
uv run alembic upgrade head
```

Generate a migration after adding ORM models:

```bash
uv run alembic revision --autogenerate -m "describe schema change"
uv run alembic upgrade head
```

Run backend:

```bash
uv run uvicorn agent_fabric.main:app --reload --host 127.0.0.1 --port 8000
```

Readiness checks PostgreSQL connectivity. Liveness only checks that the API process responds.


## Core domain models

BUILD-04 introduces the client, team, user, membership, role and permission models. See `../README_BUILD_04.md` for migration and validation instructions.
