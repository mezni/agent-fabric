import asyncio
import time
from typing import Any

import httpx
import jwt
from jwt import PyJWK

from agent_fabric.core.config import Settings


class AuthenticationError(Exception):
    """Raised when an OIDC access token cannot be trusted."""


class OIDCConfigurationError(Exception):
    """Raised when OIDC is not configured or the identity provider is unavailable."""


class OIDCVerifier:
    """Asynchronous JWKS-backed JWT verifier for a configured OIDC issuer.

    This implementation intentionally accepts one configured signing algorithm
    (RS256 by default). Issuer, audience, expiry, issued-at and subject claims
    are validated. The frontend remains responsible for the interactive OIDC
    Authorization Code + PKCE flow.
    """

    def __init__(self, settings: Settings, http_client: httpx.AsyncClient) -> None:
        self.settings = settings
        self.http_client = http_client
        self._jwks: dict[str, dict[str, Any]] = {}
        self._expires_at = 0.0
        self._lock = asyncio.Lock()

    async def _load_jwks(self, *, force: bool = False) -> dict[str, dict[str, Any]]:
        if not self.settings.oidc_enabled:
            raise OIDCConfigurationError("OIDC authentication is not enabled.")
        if not all((self.settings.oidc_issuer, self.settings.oidc_audience, self.settings.oidc_jwks_url)):
            raise OIDCConfigurationError("OIDC issuer, audience and JWKS URL must be configured.")

        async with self._lock:
            if not force and self._jwks and time.monotonic() < self._expires_at:
                return self._jwks
            try:
                response = await self.http_client.get(self.settings.oidc_jwks_url)
                response.raise_for_status()
                payload = response.json()
            except (httpx.HTTPError, ValueError) as exc:
                raise OIDCConfigurationError("Unable to retrieve OIDC signing keys.") from exc

            keys = payload.get("keys") if isinstance(payload, dict) else None
            if not isinstance(keys, list):
                raise OIDCConfigurationError("OIDC JWKS response has no valid keys collection.")
            self._jwks = {
                item["kid"]: item
                for item in keys
                if isinstance(item, dict)
                and isinstance(item.get("kid"), str)
                and item.get("kty") == "RSA"
                and item.get("use", "sig") == "sig"
            }
            if not self._jwks:
                raise OIDCConfigurationError("OIDC JWKS contains no supported RSA signing keys.")
            self._expires_at = time.monotonic() + max(30, self.settings.oidc_jwks_cache_seconds)
            return self._jwks

    async def verify(self, token: str) -> dict[str, Any]:
        try:
            header = jwt.get_unverified_header(token)
        except jwt.PyJWTError as exc:
            raise AuthenticationError("Bearer token header is invalid.") from exc

        if header.get("alg") != self.settings.oidc_algorithm:
            raise AuthenticationError("Bearer token uses an unsupported signing algorithm.")
        kid = header.get("kid")
        if not isinstance(kid, str) or not kid:
            raise AuthenticationError("Bearer token has no signing key identifier.")

        keys = await self._load_jwks()
        jwk = keys.get(kid)
        if jwk is None:
            keys = await self._load_jwks(force=True)
            jwk = keys.get(kid)
        if jwk is None:
            raise AuthenticationError("Bearer token signing key is unknown.")

        try:
            signing_key = PyJWK.from_dict(jwk, algorithm=self.settings.oidc_algorithm).key
            claims = jwt.decode(
                token,
                signing_key,
                algorithms=[self.settings.oidc_algorithm],
                audience=self.settings.oidc_audience,
                issuer=self.settings.oidc_issuer,
                leeway=self.settings.oidc_clock_skew_seconds,
                options={"require": ["exp", "iat", "sub"]},
            )
        except jwt.PyJWTError as exc:
            raise AuthenticationError("Bearer token validation failed.") from exc

        if not isinstance(claims.get("sub"), str) or not claims["sub"].strip():
            raise AuthenticationError("Bearer token subject is invalid.")
        return claims
