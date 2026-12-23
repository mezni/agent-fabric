import json
from dataclasses import FrozenInstanceError
from uuid import uuid4

import pytest

from agent_fabric.core.agents.entities.agent_version import AgentVersion


def create_version(configuration_json: str) -> AgentVersion:
    return AgentVersion.create(
        agent_id=uuid4(),
        tenant_id=uuid4(),
        version=1,
        configuration_json=configuration_json,
        published_by=uuid4(),
    )


def test_create_immutable_version() -> None:
    version = create_version('{"agent": {"name": "reviewer"}}')

    assert version.version == 1
    assert version.verify_integrity()


def test_configuration_is_canonicalized() -> None:
    version = create_version('{ "agent": { "name": "reviewer" } }')

    assert version.configuration_json == json.dumps(
        {"agent": {"name": "reviewer"}},
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )


def test_equivalent_json_has_same_checksum() -> None:
    first = create_version('{"a": 1, "b": 2}')
    second = create_version('{"b": 2, "a": 1}')

    assert first.checksum == second.checksum


def test_version_is_immutable() -> None:
    version = create_version('{"agent": {}}')

    with pytest.raises(FrozenInstanceError):
        version.version = 2  # type: ignore[misc]


@pytest.mark.parametrize("version_number", [0, -1])
def test_invalid_version_number_is_rejected(
    version_number: int,
) -> None:
    with pytest.raises(ValueError):
        AgentVersion.create(
            agent_id=uuid4(),
            tenant_id=uuid4(),
            version=version_number,
            configuration_json='{"agent": {}}',
            published_by=uuid4(),
        )


def test_invalid_json_is_rejected() -> None:
    with pytest.raises(ValueError):
        create_version("{invalid json}")


def test_non_object_json_is_rejected() -> None:
    with pytest.raises(ValueError):
        create_version('["not", "an", "object"]')


def test_tampered_checksum_is_detected() -> None:
    version = create_version('{"agent": {}}')

    tampered = object.__new__(AgentVersion)

    object.__setattr__(tampered, "agent_id", version.agent_id)
    object.__setattr__(tampered, "tenant_id", version.tenant_id)
    object.__setattr__(tampered, "version", version.version)
    object.__setattr__(tampered, "configuration_json", '{"agent": {"x": 1}}')
    object.__setattr__(tampered, "checksum", version.checksum)
    object.__setattr__(tampered, "published_by", version.published_by)
    object.__setattr__(tampered, "published_at", version.published_at)
    object.__setattr__(tampered, "id", version.id)

    assert not tampered.verify_integrity()
