from uuid import uuid4

import pytest

from agent_fabric.security.tenant_context import (
    clear_tenant_context,
    set_tenant_context,
)


class RecordingSession:
    def __init__(self):
        self.calls = []

    async def execute(self, statement, parameters):
        self.calls.append((str(statement), parameters))


@pytest.mark.asyncio
async def test_set_tenant_context_uses_transaction_local_setting():
    session = RecordingSession()
    client_id = uuid4()

    await set_tenant_context(session, client_id)

    assert len(session.calls) == 1
    statement, parameters = session.calls[0]
    assert "set_config" in statement
    assert parameters["setting_name"] == "app.current_client_id"
    assert parameters["setting_value"] == str(client_id)
    assert "true" in statement


@pytest.mark.asyncio
async def test_clear_tenant_context_sets_empty_value():
    session = RecordingSession()

    await clear_tenant_context(session)

    assert session.calls[0][1] == {
        "setting_name": "app.current_client_id",
        "setting_value": "",
    }
