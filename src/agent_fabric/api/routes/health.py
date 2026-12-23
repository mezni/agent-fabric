from fastapi import APIRouter
from fastapi.responses import JSONResponse

from agent_fabric.api.schemas.health import (
    ComponentHealth,
    ReadinessResponse,
)
from agent_fabric.core.services.health_service import (
    get_readiness_status,
)


router = APIRouter(tags=["Health"])


@router.get("/health")
async def liveness() -> dict[str, str]:
    """
    Confirm that the API process is running.

    This endpoint deliberately does not check infrastructure.
    """

    return {"status": "healthy"}


@router.get(
    "/health/ready",
    response_model=ReadinessResponse,
)
async def readiness() -> ReadinessResponse | JSONResponse:
    """
    Confirm that mandatory infrastructure dependencies are available.
    """

    components = await get_readiness_status()

    all_healthy = all(components.values())

    response = ReadinessResponse(
        status="healthy" if all_healthy else "unhealthy",
        components={
            name: ComponentHealth(status="healthy" if healthy else "unhealthy")
            for name, healthy in components.items()
        },
    )

    if not all_healthy:
        return JSONResponse(
            status_code=503,
            content=response.model_dump(),
        )

    return response
