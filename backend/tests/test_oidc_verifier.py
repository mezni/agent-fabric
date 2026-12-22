import pytest
import httpx

from agent_fabric.core.config import Settings
from agent_fabric.security.oidc import OIDCConfigurationError, OIDCVerifier


@pytest.mark.asyncio
async def test_verifier_rejects_when_oidc_is_disabled():
    settings = Settings(oidc_enabled=False)
    async with httpx.AsyncClient() as client:
        verifier = OIDCVerifier(settings, client)
        with pytest.raises(OIDCConfigurationError):
            await verifier._load_jwks()


@pytest.mark.asyncio
async def test_verifier_requires_complete_oidc_configuration():
    settings = Settings(
        oidc_enabled=True,
        oidc_issuer="https://issuer.example.test",
        oidc_audience="agent-fabric-api",
        oidc_jwks_url="",
    )
    async with httpx.AsyncClient() as client:
        verifier = OIDCVerifier(settings, client)
        with pytest.raises(OIDCConfigurationError):
            await verifier._load_jwks()
