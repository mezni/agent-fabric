from dataclasses import dataclass, field
from typing import Any
from uuid import UUID


@dataclass(frozen=True, slots=True)
class ResourceContext:
    """Attributes supplied by the server after loading the target resource."""
    resource_type: str
    resource_id: UUID | str | None = None
    client_id: UUID | None = None
    team_id: UUID | None = None
    attributes: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class AuthorizationContext:
    client_id: UUID
    team_id: UUID | None = None
    environment: str = "development"
    attributes: dict[str, Any] = field(default_factory=dict)
