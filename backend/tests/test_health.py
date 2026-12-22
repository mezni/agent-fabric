from fastapi.testclient import TestClient

from agent_fabric.main import app

client = TestClient(app)


def test_liveness_returns_alive() -> None:
    response = client.get("/api/v1/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "alive"}


def test_request_id_is_returned() -> None:
    response = client.get(
        "/api/v1/health/live",
        headers={"X-Request-ID": "test-request-123"},
    )

    assert response.headers["X-Request-ID"] == "test-request-123"


def test_invalid_request_id_is_replaced() -> None:
    response = client.get(
        "/api/v1/health/live",
        headers={"X-Request-ID": "invalid request id"},
    )

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] != "invalid request id"


def test_readiness_returns_503_when_dependency_fails(
    monkeypatch,
) -> None:
    from agent_fabric.api import health

    monkeypatch.setattr(health, "check_postgres", lambda: True)
    monkeypatch.setattr(health, "check_rabbitmq", lambda: False)
    monkeypatch.setattr(health, "check_rustfs", lambda: True)

    response = client.get("/api/v1/health/ready")

    assert response.status_code == 503
    assert response.json()["status"] == "not_ready"
    assert response.json()["dependencies"]["rabbitmq"] is False
