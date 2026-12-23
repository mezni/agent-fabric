from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI

from agent_fabric.adapters.persistence.postgres.engine import engine
from agent_fabric.api.routes.authentication import router as authentication_router
from agent_fabric.api.routes.health import router as health_router
from agent_fabric.config import get_settings
from agent_fabric.api.routes.agents import router as agents_router

app.include_router(agents_router)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    yield
    await engine.dispose()


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    debug=settings.app_debug,
    lifespan=lifespan,
)

app.include_router(health_router)
app.include_router(authentication_router)


@app.get("/")
async def root() -> dict[str, str]:
    return {
        "application": settings.app_name,
        "environment": settings.app_env,
    }
