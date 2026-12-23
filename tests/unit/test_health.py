from fastapi.testclient import TestClient

from agent_fabric.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "application": "agent-fabric",
    }


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["name"] == "Agent Fabric"
    assert response.json()["version"] == "0.1.0"
