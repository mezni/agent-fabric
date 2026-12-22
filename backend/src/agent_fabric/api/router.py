from fastapi import APIRouter

from agent_fabric.api.routes.health import router as health_router
from agent_fabric.api.routes.auth import router as auth_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(auth_router)
