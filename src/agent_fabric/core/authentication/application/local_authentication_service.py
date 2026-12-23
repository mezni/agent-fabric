from agent_fabric.core.identity.entities.user import User
from agent_fabric.core.identity.entities.credential import Credential
from agent_fabric.core.identity.enums.user_status import UserStatus
from agent_fabric.core.identity.value_objects.email import Email
from agent_fabric.core.identity.value_objects.password_hash import PasswordHash
from agent_fabric.core.identity.ports.password_hasher import PasswordHasher
from agent_fabric.core.ports.unit_of_work import UnitOfWork
from agent_fabric.core.ports.repository import Repository
from agent_fabric.core.authentication.application.exceptions import (
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
)
from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
)
from agent_fabric.core.authentication.ports.token_service import AccessTokenIssuer


class LocalAuthenticationService:
    def __init__(
        self,
        uow: UnitOfWork,
        password_hasher: PasswordHasher,
        token_issuer: AccessTokenIssuer,
        dummy_password_hash: PasswordHash,
    ) -> None:
        self._uow = uow
        self._password_hasher = password_hasher
        self._token_issuer = token_issuer
        self._dummy_password_hash = dummy_password_hash

    async def register(
        self,
        *,
        email: str,
        display_name: str,
        password: str,
    ) -> User:
        email_value = Email(email)

        # Argon2 is intentionally performed before opening the transaction.
        password_hash = self._password_hasher.hash_password(password)

        user = User(
            email=email_value,
            display_name=display_name,
        )

        credential = Credential(
            user_id=user.id,
            password_hash=password_hash,
        )

        async with self._uow:
            existing = await self._uow.repository(User).get_by_email(
                email_value.value
            )

            if existing is not None:
                raise EmailAlreadyRegisteredError(
                    "An account with this email already exists."
                )

            await self._uow.repository(User).add(user)

            await self._uow.repository(Credential).add(credential)

            await self._uow.commit()

        return user

    async def login(
        self,
        *,
        email: str,
        password: str,
    ) -> dict[str, str | int]:
        try:
            normalized_email = Email(email).value
        except (TypeError, ValueError):
            normalized_email = ""

        user = await self._uow.repository(User).get_by_email(normalized_email)

        if user is None:
            raise InvalidCredentialsError("Invalid email or password.")

        credential = (
            await self._uow.repository(Credential).get_by_credential_user_id(
                user.id
            )
            if user.id
            else None
        )

        stored_hash = (
            PasswordHash(credential.password_hash)
            if credential is not None
            else self._dummy_password_hash
        )

        password_is_valid = self._password_hasher.verify_password(
            password,
            stored_hash,
        )

        if (
            user is None
            or credential is None
            or not password_is_valid
            or user.status != UserStatus.ACTIVE.value
        ):
            raise InvalidCredentialsError("Invalid email or password.")

        principal = AuthenticatedPrincipal.user(user.id)
        # settings would be injected or accessed from context

        access_token = await self._token_issuer.issue(
            principal=principal,
            expires_in_seconds=3600,  # default; would come from config
        )

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": 3600,
        }
