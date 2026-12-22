# Agent Fabric Backend

## Run locally

```bash
uv sync --all-groups
uv run uvicorn agent_fabric.main:app --reload --host 127.0.0.1 --port 8000
```

## Configuration

Copy `.env.example` to `.env`. Settings use the `AGENT_FABRIC_` environment prefix.

## Operations endpoints

- `GET /api/v1/health/live`: process liveness.
- `GET /api/v1/health/ready`: application startup readiness. External dependency checks will be added with those integrations.

## Quality checks

```bash
uv run ruff check .
uv run pytest
```
