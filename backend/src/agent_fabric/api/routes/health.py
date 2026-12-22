from fastapi import APIRouter, HTTPException, Request, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter(tags=["operations"])


@router.get("/health/live", summary="Liveness probe")
async def liveness() -> dict[str, str]:
    """Indicate that the API process is running."""
    return {"status": "ok"}


@router.get("/health/ready", summary="Readiness probe")
async def readiness(request: Request) -> dict[str, str]:
    """Check startup state and database connectivity."""
    if not request.app.state.started:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Application is starting"
        )

    try:
        async with request.app.state.db_engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unavailable",
        ) from exc

    return {"status": "ready", "application": request.app.title, "database": "connected"}
