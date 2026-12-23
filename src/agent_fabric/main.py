from contextlib import asynccontextmanager

from fastapi import FastAPI

from agent_fabric.adapters.persistence.postgres import engine
from agent_fabric.config import get_settings


settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application resources."""

    yield

    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    description="Enterprise Agent Execution Platform",
    version="0.1.0",
    debug=settings.app_debug,
    lifespan=lifespan,
)


@app.get("/health", tags=["Health"])
async def health_check() -> dict[str, str]:
    return {
        "status": "healthy",
        "application": "agent-fabric",
        "environment": settings.app_env,
    }


@app.get("/", tags=["System"])
async def root() -> dict[str, str]:
    return {
        "name": settings.app_name,
        "version": "0.1.0",
    }
