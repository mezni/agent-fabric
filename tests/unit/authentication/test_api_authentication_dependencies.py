from collections.abc import Iterator
from uuid import uuid4

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from agent_fabric.adapters.authentication import JwtTokenService
from agent_fabric.api.dependencies import authentication
from agent_fabric.core.authentication import AuthenticatedPrincipal, PrincipalType

ISSUER = "https://agent-fabric.test"
AUDIENCE = "agent-fabric-api-test"


@pytest.fixture
def key_paths(tmp_path):
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=3072,
    )

    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )

    public_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )

    private_path = tmp_path / "private.pem"
    public_path = tmp_path / "public.pem"

    private_path.write_bytes(private_pem)
    public_path.write_bytes(public_pem)

    return private_path, public_path


@pytest.fixture
def token_service(key_paths):
    private_path, public_path = key_paths

    return JwtTokenService(
        private_key_path=private_path,
        public_key_path=public_path,
        issuer=ISSUER,
        audience=AUDIENCE,
    )


@pytest.fixture
def app(token_service: JwtTokenService) -> Iterator[FastAPI]:
    application = FastAPI()
    application.dependency_overrides[authentication.get_access_token_verifier] = (
        lambda: token_service
    )

    @application.get("/principal")
    async def principal_route(
        principal: AuthenticatedPrincipal = Depends(
            authentication.get_current_principal
        ),
    ) -> dict[str, str]:
        return {
            "principal_id": str(principal.principal_id),
            "principal_type": principal.principal_type.value,
        }

    @application.get("/user")
    async def user_route(
        principal: AuthenticatedPrincipal = Depends(authentication.get_current_user),
    ) -> dict[str, str]:
        return {"principal_id": str(principal.principal_id)}

    @application.get("/service")
    async def service_route(
        principal: AuthenticatedPrincipal = Depends(
            authentication.get_current_service_identity
        ),
    ) -> dict[str, str]:
        return {"principal_id": str(principal.principal_id)}

    @application.get("/user-only")
    async def user_only_route(
        principal: AuthenticatedPrincipal = Depends(
            authentication.require_principal_type(PrincipalType.USER)
        ),
    ) -> dict[str, str]:
        return {"principal_id": str(principal.principal_id)}

    yield application

    application.dependency_overrides.clear()


def test_access_token_verifier_provider_is_cached(
    monkeypatch: pytest.MonkeyPatch,
    key_paths,
) -> None:
    private_path, public_path = key_paths

    class FakeSettings:
        jwt_private_key_path = str(private_path)
        jwt_public_key_path = str(public_path)
        jwt_issuer = ISSUER
        jwt_audience = AUDIENCE
        jwt_access_token_ttl_seconds = 900
        jwt_configuration_is_valid = True

    authentication.get_access_token_verifier.cache_clear()
    monkeypatch.setattr(authentication, "get_settings", lambda: FakeSettings())

    try:
        first = authentication.get_access_token_verifier()
        second = authentication.get_access_token_verifier()

        assert isinstance(first, JwtTokenService)
        assert first is second
    finally:
        authentication.get_access_token_verifier.cache_clear()


def test_access_token_verifier_provider_rejects_incomplete_settings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class FakeSettings:
        jwt_private_key_path = None
        jwt_public_key_path = None
        jwt_issuer = ISSUER
        jwt_audience = AUDIENCE
        jwt_access_token_ttl_seconds = 900
        jwt_configuration_is_valid = False

    authentication.get_access_token_verifier.cache_clear()
    monkeypatch.setattr(authentication, "get_settings", lambda: FakeSettings())

    with pytest.raises(RuntimeError):
        authentication.get_access_token_verifier()


def test_missing_credentials_returns_401(app: FastAPI) -> None:
    with TestClient(app) as client:
        response = client.get("/principal")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_invalid_token_returns_401(app: FastAPI) -> None:
    with TestClient(app) as client:
        response = client.get(
            "/principal",
            headers={"Authorization": "Bearer not-a-valid-token"},
        )

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


async def test_user_token_is_accepted_for_user_dependencies(
    app: FastAPI,
    token_service: JwtTokenService,
) -> None:
    user_id = uuid4()
    token = await token_service.issue(
        principal=AuthenticatedPrincipal.user(user_id),
        expires_in_seconds=300,
    )
    headers = {"Authorization": f"Bearer {token}"}

    with TestClient(app) as client:
        principal_response = client.get("/principal", headers=headers)
        user_response = client.get("/user", headers=headers)
        user_only_response = client.get("/user-only", headers=headers)
        service_response = client.get("/service", headers=headers)

    assert principal_response.status_code == 200
    assert principal_response.json() == {
        "principal_id": str(user_id),
        "principal_type": PrincipalType.USER.value,
    }
    assert user_response.status_code == 200
    assert user_response.json() == {"principal_id": str(user_id)}
    assert user_only_response.status_code == 200
    assert user_only_response.json() == {"principal_id": str(user_id)}
    assert service_response.status_code == 403


async def test_service_token_is_accepted_for_service_dependencies(
    app: FastAPI,
    token_service: JwtTokenService,
) -> None:
    service_id = uuid4()
    token = await token_service.issue(
        principal=AuthenticatedPrincipal.service_identity(service_id),
        expires_in_seconds=300,
    )
    headers = {"Authorization": f"Bearer {token}"}

    with TestClient(app) as client:
        principal_response = client.get("/principal", headers=headers)
        service_response = client.get("/service", headers=headers)
        user_response = client.get("/user", headers=headers)
        user_only_response = client.get("/user-only", headers=headers)

    assert principal_response.status_code == 200
    assert principal_response.json() == {
        "principal_id": str(service_id),
        "principal_type": PrincipalType.SERVICE_IDENTITY.value,
    }
    assert service_response.status_code == 200
    assert service_response.json() == {"principal_id": str(service_id)}
    assert user_response.status_code == 403
    assert user_only_response.status_code == 403


def test_require_principal_type_annotates_expected_type() -> None:
    assert (
        authentication.require_principal_type.__annotations__["expected_type"]
        is PrincipalType
    )
