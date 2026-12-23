from uuid import uuid4

import pytest

from agent_fabric.core.agents.entities.agent_definition import (
    AgentDefinition,
)
from agent_fabric.core.agents.enums.agent_status import AgentStatus
from agent_fabric.core.agents.exceptions import (
    InvalidAgentTransitionError,
)
from agent_fabric.core.agents.value_objects.agent_name import AgentName
from agent_fabric.core.agents.value_objects.agent_slug import AgentSlug
from agent_fabric.core.agents.value_objects.agent_description import (
    AgentDescription,
)


def create_agent() -> AgentDefinition:
    return AgentDefinition(
        tenant_id=uuid4(),
        name=AgentName("Code Reviewer"),
        slug=AgentSlug("code-reviewer"),
        description=AgentDescription("Reviews code."),
    )


def test_new_agent_starts_as_draft() -> None:
    agent = create_agent()

    assert agent.status == AgentStatus.DRAFT
    assert not agent.can_execute


def test_draft_can_be_activated() -> None:
    agent = create_agent()

    agent.activate()

    assert agent.status == AgentStatus.ACTIVE
    assert agent.can_execute


def test_active_agent_remains_active() -> None:
    agent = create_agent()
    agent.activate()

    agent.activate()

    assert agent.status == AgentStatus.ACTIVE


def test_archived_agent_cannot_be_published() -> None:
    agent = create_agent()
    agent.archive()

    with pytest.raises(InvalidAgentTransitionError):
        agent.assert_can_publish()


def test_archived_agent_cannot_be_activated() -> None:
    agent = create_agent()
    agent.archive()

    with pytest.raises(InvalidAgentTransitionError):
        agent.activate()


def test_archiving_active_agent_disables_execution() -> None:
    agent = create_agent()
    agent.activate()

    agent.archive()

    assert agent.status == AgentStatus.ARCHIVED
    assert not agent.can_execute


def test_archiving_is_idempotent() -> None:
    agent = create_agent()

    agent.archive()
    agent.archive()

    assert agent.status == AgentStatus.ARCHIVED
