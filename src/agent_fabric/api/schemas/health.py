from typing import Literal

from pydantic import BaseModel, Field


HealthStatus = Literal["healthy", "unhealthy"]


class ComponentHealth(BaseModel):
    status: HealthStatus


class ReadinessResponse(BaseModel):
    status: HealthStatus
    components: dict[str, ComponentHealth] = Field(default_factory=dict)
