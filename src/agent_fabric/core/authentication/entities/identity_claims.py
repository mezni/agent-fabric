from dataclasses import dataclass
from datetime import datetime

from agent_fabric.core.identity.enums import IdentityProviderType
from agent_fabric.core.identity.value_objects import Email


@dataclass(frozen=True, slots=True)
class IdentityClaims:
    issuer: str
    subject: str
    provider: IdentityProviderType
    issued_at: datetime
    expires_at: datetime
    email: Email | None = None
    display_name: str | None = None
    email_verified: bool = False

    def __post_init__(self) -> None:
        if not self.issuer or self.issuer != self.issuer.strip():
            raise ValueError("Issuer cannot be empty or contain surrounding spaces.")

        if not self.subject or self.subject != self.subject.strip():
            raise ValueError("Subject cannot be empty or contain surrounding spaces.")

        if not isinstance(self.provider, IdentityProviderType):
            raise TypeError("provider must be an IdentityProviderType.")

        if self.issued_at.tzinfo is None or self.expires_at.tzinfo is None:
            raise ValueError("Identity claim timestamps must be timezone-aware.")

        if self.expires_at <= self.issued_at:
            raise ValueError("expires_at must be later than issued_at.")

        if self.display_name is not None:
            normalized = self.display_name.strip()

            if not normalized:
                raise ValueError("display_name cannot be blank when provided.")

            if len(normalized) > 150:
                raise ValueError("display_name cannot exceed 150 characters.")

            object.__setattr__(self, "display_name", normalized)
