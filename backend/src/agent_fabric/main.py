from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
import httpx

from agent_fabric.api.router import api_router
from agent_fabric.core.config import get_settings
from agent_fabric.core.errors import register_exception_handlers
from agent_fabric.db.session import create_database_engine, create_session_factory
from agent_fabric.security.oidc import OIDCVerifier

settings = get_settings()
logging.basicConfig(level=settings.log_level.upper())
logger = logging.getLogger("agent_fabric")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Create and dispose process-scoped database resources."""
    logger.info("Starting %s in %s", settings.app_name, settings.environment)
    engine = create_database_engine(settings)
    app.state.db_engine = engine
    app.state.session_factory = create_session_factory(engine)
    http_client = httpx.AsyncClient(timeout=httpx.Timeout(5.0, connect=3.0))
    app.state.http_client = http_client
    app.state.oidc_verifier = OIDCVerifier(settings, http_client)
    app.state.started = True
    try:
        yield
    finally:
        app.state.started = False
        await http_client.aclose()
        await engine.dispose()
        logger.info("Stopped %s", settings.app_name)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Governed agent execution platform",
        docs_url="/docs" if settings.docs_enabled else None,
        redoc_url="/redoc" if settings.docs_enabled else None,
        openapi_url="/openapi.json" if settings.docs_enabled else None,
        lifespan=lifespan,
    )
    app.state.started = False
    app.include_router(api_router, prefix=settings.api_v1_prefix)
    register_exception_handlers(app)
    return app


app = create_app()
