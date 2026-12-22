from fastapi import FastAPI

from agent_fabric.api.router import router
from agent_fabric.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    debug=settings.app_debug,
)

app.include_router(router, prefix="/api/v1")
