from collections.abc import AsyncIterator

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession

from agent_fabric.api.dependencies.database import get_db_session


app = FastAPI()


@app.get("/test-database")
async def test_database_dependency(
    db: AsyncSession = Depends(get_db_session),
):
    return {"dependency_injected": db is not None}


async def override_db_session() -> AsyncIterator[AsyncSession]:
    # This object is used only to verify dependency resolution.
    # No database operations are performed.
    yield object()  # type: ignore[misc]


def test_database_dependency_can_be_overridden() -> None:
    app.dependency_overrides[get_db_session] = override_db_session

    try:
        with TestClient(app) as client:
            response = client.get("/test-database")

        assert response.status_code == 200
        assert response.json() == {"dependency_injected": True}

    finally:
        app.dependency_overrides.clear()
