from uuid import uuid4

import pytest

from agent_fabric.core.agents.entities.agent_draft import AgentDraft


def test_create_draft() -> None:
    draft = AgentDraft(
        agent_id=uuid4(),
        tenant_id=uuid4(),
        configuration_json='{"agent": {}}',
        based_on_version=1,
    )

    assert draft.revision == 1
    assert draft.based_on_version == 1


def test_update_draft_increments_revision() -> None:
    draft = AgentDraft(
        agent_id=uuid4(),
        tenant_id=uuid4(),
        configuration_json='{"agent": {}}',
    )

    draft.update_configuration('{"agent": {"name": "Updated"}}')

    assert draft.revision == 2
    assert '"Updated"' in draft.configuration_json


def test_update_draft_records_actor() -> None:
    actor_id = uuid4()

    draft = AgentDraft(
        agent_id=uuid4(),
        tenant_id=uuid4(),
        configuration_json='{"agent": {}}',
    )

    draft.update_configuration(
        '{"agent": {}}',
        updated_by=actor_id,
    )

    assert draft.updated_by == actor_id


@pytest.mark.parametrize("revision", [0, -1])
def test_invalid_revision_is_rejected(revision: int) -> None:
    with pytest.raises(ValueError):
        AgentDraft(
            agent_id=uuid4(),
            tenant_id=uuid4(),
            configuration_json='{"agent": {}}',
            revision=revision,
        )


def test_empty_configuration_is_rejected() -> None:
    with pytest.raises(ValueError):
        AgentDraft(
            agent_id=uuid4(),
            tenant_id=uuid4(),
            configuration_json=" ",
        )


def test_update_empty_configuration_is_rejected() -> None:
    draft = AgentDraft(
        agent_id=uuid4(),
        tenant_id=uuid4(),
        configuration_json='{"agent": {}}',
    )

    with pytest.raises(ValueError):
        draft.update_configuration("")

    assert draft.revision == 1
