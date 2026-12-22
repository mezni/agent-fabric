from dataclasses import dataclass
from uuid import UUID

from agent_fabric.domain.models.identity import Membership, User


@dataclass(frozen=True, slots=True)
class AuthenticatedPrincipal:
    user: User
    subject: str
    issuer: str


@dataclass(frozen=True, slots=True)
class TenantPrincipal:
    principal: AuthenticatedPrincipal
    membership: Membership
    client_id: UUID
