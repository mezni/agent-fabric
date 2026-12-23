from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient

from agent_fabric.core.services import health_service
from agent_fabric.main import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def test_liveness_returns_healthy(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_readiness_returns_healthy_when_dependencies_are_available(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        health_service,
        "check_postgres",
        AsyncMock(return_value=True),
    )
    monkeypatch.setattr(
        health_service,
        "check_rabbitmq",
        AsyncMock(return_value=True),
    )

    response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "components": {
            "postgres": {"status": "healthy"},
            "rabbitmq": {"status": "healthy"},
        },
    }


def test_readiness_returns_503_when_postgres_is_unavailable(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        health_service,
        "check_postgres",
        AsyncMock(return_value=False),
    )
    monkeypatch.setattr(
        health_service,
        "check_rabbitmq",
        AsyncMock(return_value=True),
    )

    response = client.get("/health/ready")

    assert response.status_code == 503
    assert response.json()["status"] == "unhealthy"
    assert response.json()["components"]["postgres"]["status"] == "unhealthy"


def test_readiness_returns_503_when_rabbitmq_is_unavailable(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        health_service,
        "check_postgres",
        AsyncMock(return_value=True),
    )
    monkeypatch.setattr(
        health_service,
        "check_rabbitmq",
        AsyncMock(return_value=False),
    )

    response = client.get("/health/ready")

    assert response.status_code == 503
    assert response.json()["status"] == "unhealthy"
    assert response.json()["components"]["rabbitmq"]["status"] == "unhealthy"
