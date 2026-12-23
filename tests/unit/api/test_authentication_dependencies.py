from uuid import uuid4

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from agent_fabric.api.dependencies.authentication import (
    get_access_token_verifier,
    get_current_principal,
    get_current_service_identity,
    get_current_user,
)
from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
)
from agent_fabric.core.authentication.enums.principal_type import PrincipalType
from agent_fabric.core.authentication.exceptions import InvalidAccessTokenError


class FakeTokenVerifier:
    def __init__(self, principal: AuthenticatedPrincipal | None = None):
        self.principal = principal

    def verify(self, token: str) -> AuthenticatedPrincipal:
        if token == "invalid":
            raise InvalidAccessTokenError("Invalid token.")

        if self.principal is None:
            raise InvalidAccessTokenError("Invalid token.")

        if token != "valid":
            raise InvalidAccessTokenError("Invalid token.")

        return self.principal


def create_test_app(
    principal: AuthenticatedPrincipal | None = None,
) -> FastAPI:
    app = FastAPI()

    verifier = FakeTokenVerifier(principal)

    app.dependency_overrides[get_access_token_verifier] = lambda: verifier

    @app.get("/protected")
    async def protected(
        current: AuthenticatedPrincipal = Depends(get_current_principal),
    ):
        return {
            "principal_id": str(current.principal_id),
            "principal_type": current.principal_type.value,
        }

    @app.get("/user-only")
    async def user_only(
        current: AuthenticatedPrincipal = Depends(get_current_user),
    ):
        return {"principal_id": str(current.principal_id)}

    @app.get("/service-only")
    async def service_only(
        current: AuthenticatedPrincipal = Depends(get_current_service_identity),
    ):
        return {"principal_id": str(current.principal_id)}

    return app


def test_missing_bearer_token_returns_401() -> None:
    app = create_test_app(AuthenticatedPrincipal.user(uuid4()))

    response = TestClient(app).get("/protected")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_invalid_bearer_token_returns_401() -> None:
    app = create_test_app(AuthenticatedPrincipal.user(uuid4()))

    response = TestClient(app).get(
        "/protected",
        headers={"Authorization": "Bearer invalid"},
    )

    assert response.status_code == 401


def test_valid_user_token_returns_principal() -> None:
    user_id = uuid4()
    app = create_test_app(AuthenticatedPrincipal.user(user_id))

    response = TestClient(app).get(
        "/protected",
        headers={"Authorization": "Bearer valid"},
    )

    assert response.status_code == 200
    assert response.json()["principal_id"] == str(user_id)
    assert response.json()["principal_type"] == PrincipalType.USER.value


def test_user_dependency_rejects_service_identity() -> None:
    service_id = uuid4()
    app = create_test_app(AuthenticatedPrincipal.service_identity(service_id))

    response = TestClient(app).get(
        "/user-only",
        headers={"Authorization": "Bearer valid"},
    )

    assert response.status_code == 403


def test_service_dependency_rejects_user() -> None:
    app = create_test_app(AuthenticatedPrincipal.user(uuid4()))

    response = TestClient(app).get(
        "/service-only",
        headers={"Authorization": "Bearer valid"},
    )

    assert response.status_code == 403


def test_service_dependency_accepts_service_identity() -> None:
    service_id = uuid4()
    app = create_test_app(AuthenticatedPrincipal.service_identity(service_id))

    response = TestClient(app).get(
        "/service-only",
        headers={"Authorization": "Bearer valid"},
    )

    assert response.status_code == 200
    assert response.json()["principal_id"] == str(service_id)
