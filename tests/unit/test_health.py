from fastapi.testclient import TestClient

from agent_fabric.config import get_settings
from agent_fabric.main import app

client = TestClient(app)
settings = get_settings()


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "application": "agent-fabric",
        "environment": settings.app_env,
    }


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["name"] == "Agent Fabric"
    assert response.json()["version"] == "0.1.0"
