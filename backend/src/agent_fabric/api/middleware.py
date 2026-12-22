import re
import time
from uuid import uuid4

import structlog
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

logger = structlog.get_logger(__name__)

REQUEST_ID_PATTERN = re.compile(r"^[a-zA-Z0-9._-]{1,64}$")


class RequestContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self,
        request: Request,
        call_next,
    ) -> Response:
        incoming_id = request.headers.get("X-Request-ID", "")

        request_id = incoming_id if REQUEST_ID_PATTERN.fullmatch(incoming_id) else str(uuid4())

        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(
            request_id=request_id,
            method=request.method,
            path=request.url.path,
        )

        start = time.perf_counter()

        try:
            response = await call_next(request)

            logger.info(
                "http_request_completed",
                status_code=response.status_code,
                duration_ms=round(
                    (time.perf_counter() - start) * 1000,
                    2,
                ),
            )

            response.headers["X-Request-ID"] = request_id
            return response

        except Exception:
            logger.exception("http_request_failed")
            raise

        finally:
            structlog.contextvars.clear_contextvars()
