from fastapi.testclient import TestClient

from agent_fabric.main import app

client = TestClient(app)


def test_root_endpoint() -> None:
    response = client.get("/api/v1/")

    assert response.status_code == 200
    assert response.json() == {
        "service": "agent-fabric-backend",
        "message": "Agent Fabric API",
    }
