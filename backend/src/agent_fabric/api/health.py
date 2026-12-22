from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from agent_fabric.infrastructure.database import get_db

router = APIRouter(tags=["Health"])


@router.get("/health/database")
def database_health(db: Session = Depends(get_db)) -> dict[str, str]:
    try:
        db.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "postgresql"}
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Database connection unavailable",
        ) from exc
