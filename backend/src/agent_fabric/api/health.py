import socket
from urllib.error import URLError
from urllib.request import urlopen

import structlog
from fastapi import APIRouter, Response
from sqlalchemy import text

from agent_fabric.core.config import get_settings
from agent_fabric.infrastructure.database import engine

router = APIRouter(tags=["Health"])
logger = structlog.get_logger(__name__)

settings = get_settings()


def check_postgres() -> bool:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except Exception:
        logger.warning("health_check_failed", dependency="postgres")
        return False


def check_rabbitmq() -> bool:
    try:
        with socket.create_connection(
            (settings.rabbitmq_host, settings.rabbitmq_port),
            timeout=settings.health_check_timeout_seconds,
        ):
            return True
    except OSError:
        logger.warning("health_check_failed", dependency="rabbitmq")
        return False


def check_rustfs() -> bool:
    try:
        with urlopen(
            f"{settings.rustfs_endpoint_url.rstrip('/')}/health",
            timeout=settings.health_check_timeout_seconds,
        ) as response:
            return 200 <= response.status < 300
    except (OSError, URLError, TimeoutError):
        logger.warning("health_check_failed", dependency="rustfs")
        return False


@router.get("/health/live")
def liveness() -> dict[str, str]:
    return {"status": "alive"}


@router.get("/health/ready")
def readiness(response: Response) -> dict[str, object]:
    dependencies = {
        "postgres": check_postgres(),
        "rabbitmq": check_rabbitmq(),
        "rustfs": check_rustfs(),
    }

    ready = all(dependencies.values())

    if not ready:
        response.status_code = 503

    return {
        "status": "ready" if ready else "not_ready",
        "dependencies": dependencies,
    }
