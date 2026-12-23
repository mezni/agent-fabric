from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import jwt
from jwt.exceptions import InvalidTokenError

from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
)
from agent_fabric.core.authentication.enums.principal_type import PrincipalType
from agent_fabric.core.authentication.exceptions import InvalidAccessTokenError


class JwtTokenService:
    """
    Agent Fabric JWT access-token issuer and verifier.

    Uses RS256:
    - Private key for signing.
    - Public key for verification.
    """

    ALGORITHM = "RS256"
    TOKEN_TYPE = "access"

    def __init__(
        self,
        *,
        private_key_path: str | Path,
        public_key_path: str | Path,
        issuer: str,
        audience: str,
    ) -> None:
        self._issuer = issuer.strip()
        self._audience = audience.strip()

        if not self._issuer:
            raise ValueError("JWT issuer cannot be empty.")

        if not self._audience:
            raise ValueError("JWT audience cannot be empty.")

        self._private_key = self._read_key(private_key_path)
        self._public_key = self._read_key(public_key_path)

    @staticmethod
    def _read_key(path: str | Path) -> str:
        key_path = Path(path)

        try:
            key = key_path.read_text(encoding="utf-8")
        except OSError as exc:
            raise ValueError(f"Cannot read JWT key file: {key_path}") from exc

        if not key.strip():
            raise ValueError(f"JWT key file is empty: {key_path}")

        return key

    async def issue(
        self,
        *,
        principal: AuthenticatedPrincipal,
        expires_in_seconds: int,
    ) -> str:
        if expires_in_seconds <= 0:
            raise ValueError("Token expiration must be positive.")

        if not isinstance(principal, AuthenticatedPrincipal):
            raise TypeError("principal must be an AuthenticatedPrincipal.")

        now = datetime.now(UTC)
        expires_at = now + timedelta(seconds=expires_in_seconds)

        payload = {
            "sub": str(principal.principal_id),
            "principal_type": principal.principal_type.value,
            "iss": self._issuer,
            "aud": self._audience,
            "iat": now,
            "exp": expires_at,
            "jti": str(uuid4()),
            "token_type": self.TOKEN_TYPE,
        }

        return jwt.encode(
            payload,
            self._private_key,
            algorithm=self.ALGORITHM,
        )

    async def verify(
        self,
        token: str,
    ) -> AuthenticatedPrincipal:
        if not token or not token.strip():
            raise InvalidAccessTokenError("Access token is missing.")

        try:
            payload = jwt.decode(
                token,
                self._public_key,
                algorithms=[self.ALGORITHM],
                issuer=self._issuer,
                audience=self._audience,
                options={
                    "require": [
                        "sub",
                        "principal_type",
                        "iss",
                        "aud",
                        "iat",
                        "exp",
                        "jti",
                        "token_type",
                    ],
                },
            )

            if payload["token_type"] != self.TOKEN_TYPE:
                raise InvalidAccessTokenError("Token is not an access token.")

            principal_id = payload["sub"]
            principal_type = payload["principal_type"]

            if not isinstance(principal_id, str):
                raise InvalidAccessTokenError("Invalid principal identifier.")

            if not isinstance(principal_type, str):
                raise InvalidAccessTokenError("Invalid principal type.")

            from uuid import UUID

            return AuthenticatedPrincipal(
                principal_id=UUID(principal_id),
                principal_type=PrincipalType(principal_type),
            )

        except InvalidAccessTokenError:
            raise
        except (InvalidTokenError, ValueError, TypeError, KeyError) as exc:
            raise InvalidAccessTokenError(
                "Access token is invalid or expired."
            ) from exc
