from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

from agent_fabric.core.identity.enums import IdentityProviderType


@dataclass(frozen=True, slots=True)
class ExternalIdentity:
    """
    External identity linked to an internal Agent Fabric user.

    The issuer and subject together identify the external principal.
    """

    user_id: UUID
    issuer: str
    subject: str
    provider: IdentityProviderType
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        if not self.issuer or not self.issuer.strip():
            raise ValueError("Identity issuer cannot be empty")

        if self.issuer != self.issuer.strip():
            raise ValueError("Identity issuer cannot have surrounding whitespace")

        if not self.subject or not self.subject.strip():
            raise ValueError("Identity subject cannot be empty")

        if self.subject != self.subject.strip():
            raise ValueError("Identity subject cannot have surrounding whitespace")

        if self.created_at.tzinfo is None:
            raise ValueError("Creation timestamp must be timezone-aware")
