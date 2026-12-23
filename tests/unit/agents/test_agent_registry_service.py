from contextlib import asynccontextmanager
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from agent_fabric.application.agents.exceptions import (
    AgentArchivedError,
    AgentDraftConflictError,
)
from agent_fabric.application.agents.services.agent_registry_service import (
    AgentRegistryService,
)
from agent_fabric.core.agents.enums.agent_status import AgentStatus


class FakeUnitOfWork:
    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False


@pytest.fixture
def repository():
    return MagicMock()


@pytest.fixture
def validator():
    instance = MagicMock()
    instance.validate.side_effect = lambda value: value
    return instance


@pytest.fixture
def service(repository, validator):
    return AgentRegistryService(
        repository=repository,
        validator=validator,
        unit_of_work=FakeUnitOfWork(),
    )


@pytest.mark.asyncio
async def test_publish_draft_creates_version(
    service,
    repository,
    validator,
):
    tenant_id = uuid4()
    agent_id = uuid4()
    actor_id = uuid4()

    agent = MagicMock()
    agent.status = AgentStatus.DRAFT

    draft = MagicMock()
    draft.revision = 1
    draft.configuration_json = (
        '{"api_version":"agent-fabric/v1","agent":{"name":"Reviewer"}}'
    )

    repository.lock_agent = AsyncMock(return_value=agent)
    repository.get_draft = AsyncMock(return_value=draft)
    repository.get_next_version_number = AsyncMock(return_value=1)
    repository.add_version = AsyncMock()
    repository.save_agent = AsyncMock()
    repository.delete_draft = AsyncMock()

    result = await service.publish_draft(
        tenant_id=tenant_id,
        agent_id=agent_id,
        published_by=actor_id,
        expected_revision=1,
    )

    assert result.version == 1
    assert result.verify_integrity()

    repository.add_version.assert_awaited_once()
    repository.save_agent.assert_awaited_once_with(agent)
    repository.delete_draft.assert_awaited_once_with(
        tenant_id,
        agent_id,
    )
    agent.activate.assert_called_once()


@pytest.mark.asyncio
async def test_publish_rejects_archived_agent(
    service,
    repository,
):
    agent = MagicMock()
    agent.status = AgentStatus.ARCHIVED

    repository.lock_agent = AsyncMock(return_value=agent)

    with pytest.raises(AgentArchivedError):
        await service.publish_draft(
            tenant_id=uuid4(),
            agent_id=uuid4(),
            published_by=uuid4(),
            expected_revision=1,
        )

    repository.add_version.assert_not_called()


@pytest.mark.asyncio
async def test_publish_rejects_stale_revision(
    service,
    repository,
):
    agent = MagicMock()
    agent.status = AgentStatus.DRAFT

    draft = MagicMock()
    draft.revision = 3

    repository.lock_agent = AsyncMock(return_value=agent)
    repository.get_draft = AsyncMock(return_value=draft)

    with pytest.raises(AgentDraftConflictError):
        await service.publish_draft(
            tenant_id=uuid4(),
            agent_id=uuid4(),
            published_by=uuid4(),
            expected_revision=2,
        )

    repository.add_version.assert_not_called()


@pytest.mark.asyncio
async def test_publish_revalidates_configuration(
    service,
    repository,
    validator,
):
    agent = MagicMock()
    agent.status = AgentStatus.DRAFT

    draft = MagicMock()
    draft.revision = 1
    draft.configuration_json = (
        '{"api_version":"agent-fabric/v1","agent":{"name":"Reviewer"}}'
    )

    repository.lock_agent = AsyncMock(return_value=agent)
    repository.get_draft = AsyncMock(return_value=draft)
    repository.get_next_version_number = AsyncMock(return_value=1)
    repository.add_version = AsyncMock()
    repository.save_agent = AsyncMock()
    repository.delete_draft = AsyncMock()

    await service.publish_draft(
        tenant_id=uuid4(),
        agent_id=uuid4(),
        published_by=uuid4(),
        expected_revision=1,
    )

    validator.validate.assert_called_once()
