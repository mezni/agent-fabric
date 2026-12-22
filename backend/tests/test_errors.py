from fastapi import FastAPI
from fastapi.testclient import TestClient

from agent_fabric.core.errors import ErrorResponse, register_exception_handlers


def test_application_error_uses_standard_envelope() -> None:
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/failure")
    async def failure() -> None:
        raise ErrorResponse("sample_error", "A sample error", status_code=409)

    response = TestClient(app).get("/failure")

    assert response.status_code == 409
    assert response.json() == {
        "error": {
            "code": "sample_error",
            "message": "A sample error",
            "details": {},
        }
    }


def test_validation_error_uses_standard_envelope() -> None:
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/items/{item_id}")
    async def get_item(item_id: int) -> dict[str, int]:
        return {"item_id": item_id}

    response = TestClient(app).get("/items/not-an-integer")

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
