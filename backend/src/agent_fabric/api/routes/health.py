from fastapi import APIRouter, Request

router = APIRouter(tags=["operations"])


@router.get("/health/live", summary="Liveness probe")
async def liveness() -> dict[str, str]:
    """Indicate that the API process is running."""

    return {"status": "ok"}


@router.get("/health/ready", summary="Readiness probe")
async def readiness(request: Request) -> dict[str, str]:
    """Indicate that application startup has completed."""

    return {
        "status": "ready" if request.app.state.started else "starting",
        "application": request.app.title,
    }
