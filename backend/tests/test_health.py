
from fastapi.testclient import TestClient

from agent_fabric.main import app


class _FakeConnection:
    async def execute(self, _query):
        return 1


class _FakeConnectContext:
    async def __aenter__(self):
        return _FakeConnection()

    async def __aexit__(self, exc_type, exc, tb):
        return False


class _FakeEngine:
    def connect(self):
        return _FakeConnectContext()


def test_liveness_endpoint_returns_ok() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness_endpoint_returns_ready_after_startup() -> None:
    with TestClient(app) as client:
        app.state.db_engine = _FakeEngine()
        response = client.get("/api/v1/health/ready")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "application": "Agent Fabric API",
        "database": "connected",
    }


def test_readiness_endpoint_returns_503_when_database_unavailable() -> None:
    class _BrokenConnectContext:
        async def __aenter__(self):
            raise OSError(111, "Connect call failed")

        async def __aexit__(self, exc_type, exc, tb):
            return False

    class _BrokenEngine:
        def connect(self):
            return _BrokenConnectContext()

    with TestClient(app) as client:
        app.state.db_engine = _BrokenEngine()
        response = client.get("/api/v1/health/ready")

    assert response.status_code == 503
    assert response.json() == {
        "error": {
            "code": "http_error",
            "message": "Database is unavailable",
            "details": {},
        }
    }
