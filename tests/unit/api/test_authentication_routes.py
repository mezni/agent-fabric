from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient

from agent_fabric.api.dependencies.authentication import (
    get_current_principal,
    get_local_authentication_service,
)
from agent_fabric.api.routes.authentication import router
from agent_fabric.core.authentication.application.exceptions import (
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
)
from agent_fabric.core.authentication.entities.authenticated_principal import (
    AuthenticatedPrincipal,
)
from agent_fabric.core.identity.entities.user import User
from agent_fabric.core.identity.value_objects.email import Email


class FakeAuthenticationService:
    def __init__(self) -> None:
        self.registered_user = User(
            email=Email("test@example.com"),
            display_name="Test User",
        )

    async def register(self, **kwargs):
        if kwargs["email"] == "existing@example.com":
            raise EmailAlreadyRegisteredError()
        return self.registered_user

    async def login(self, **kwargs):
        if kwargs["password"] != "CorrectPassword123!":
            raise InvalidCredentialsError()
        return {
            "access_token": "test-access-token",
            "token_type": "bearer",
            "expires_in": 900,
        }


def create_app() -> FastAPI:
    app = FastAPI()
    app.include_router(router)

    service = FakeAuthenticationService()
    app.dependency_overrides[get_local_authentication_service] = lambda: service

    return app


def test_register_returns_pending_user() -> None:
    response = TestClient(create_app()).post(
        "/api/v1/auth/register",
        json={
            "email": "test@example.com",
            "display_name": "Test User",
            "password": "StrongPassword123!",
        },
    )

    assert response.status_code == 202
    assert response.json()["email"] == "test@example.com"
    assert response.json()["status"] == "PENDING"


def test_register_rejects_duplicate_email() -> None:
    response = TestClient(create_app()).post(
        "/api/v1/auth/register",
        json={
            "email": "existing@example.com",
            "display_name": "Existing User",
            "password": "StrongPassword123!",
        },
    )

    assert response.status_code == 409


def test_register_rejects_short_password() -> None:
    response = TestClient(create_app()).post(
        "/api/v1/auth/register",
        json={
            "email": "test@example.com",
            "display_name": "Test User",
            "password": "short",
        },
    )

    assert response.status_code == 422


def test_login_returns_access_token() -> None:
    response = TestClient(create_app()).post(
        "/api/v1/auth/login",
        json={
            "email": "test@example.com",
            "password": "CorrectPassword123!",
        },
    )

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["expires_in"] == 900


def test_login_rejects_invalid_credentials() -> None:
    response = TestClient(create_app()).post(
        "/api/v1/auth/login",
        json={
            "email": "test@example.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401


def test_me_requires_authentication() -> None:
    response = TestClient(create_app()).get("/api/v1/auth/me")

    assert response.status_code == 401


def test_me_returns_authenticated_principal() -> None:
    user_id = uuid4()
    app = create_app()
    app.dependency_overrides[get_current_principal] = lambda: (
        AuthenticatedPrincipal.user(user_id)
    )

    response = TestClient(app).get("/api/v1/auth/me")

    assert response.status_code == 200
    assert response.json()["principal_id"] == str(user_id)
    assert response.json()["principal_type"] == "user"
