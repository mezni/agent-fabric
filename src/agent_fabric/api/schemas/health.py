"""Health schemas."""

from pydantic import BaseModel


class ComponentHealth(BaseModel):
    """Health status of a single component."""

    status: str


class ReadinessResponse(BaseModel):
    """Readiness response indicating overall and per-component health."""

    status: str
    components: dict[str, ComponentHealth]
