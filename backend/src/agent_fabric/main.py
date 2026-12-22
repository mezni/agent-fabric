from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI

from agent_fabric.api.health import router as health_router
from agent_fabric.api.middleware import RequestContextMiddleware
from agent_fabric.api.router import router
from agent_fabric.core.config import get_settings
from agent_fabric.infrastructure.logging import configure_logging

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_logging()

    logger = structlog.get_logger(__name__)
    logger.info(
        "application_started",
        app_name=settings.app_name,
        environment=settings.app_env,
    )

    yield

    logger.info("application_stopped")


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    debug=settings.app_debug,
    lifespan=lifespan,
)

app.add_middleware(RequestContextMiddleware)

app.include_router(router, prefix="/api/v1")
app.include_router(health_router, prefix="/api/v1")
