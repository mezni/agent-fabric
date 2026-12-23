from dataclasses import dataclass
from uuid import UUID

from agent_fabric.core.authentication.enums import PrincipalType


@dataclass(frozen=True, slots=True)
class AuthenticatedPrincipal:
    principal_id: UUID
    principal_type: PrincipalType

    def __post_init__(self) -> None:
        if not isinstance(self.principal_id, UUID):
            raise TypeError("principal_id must be a UUID.")

        if not isinstance(self.principal_type, PrincipalType):
            raise TypeError("principal_type must be a PrincipalType.")

    @classmethod
    def user(cls, user_id: UUID) -> "AuthenticatedPrincipal":
        return cls(
            principal_id=user_id,
            principal_type=PrincipalType.USER,
        )

    @classmethod
    def service_identity(
        cls,
        service_identity_id: UUID,
    ) -> "AuthenticatedPrincipal":
        return cls(
            principal_id=service_identity_id,
            principal_type=PrincipalType.SERVICE_IDENTITY,
        )
