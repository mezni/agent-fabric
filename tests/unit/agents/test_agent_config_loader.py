import pytest

from agent_fabric.adapters.agents.loading.yaml_json_agent_config_loader import (
    AgentConfigLoadingError,
    YAMLJSONAgentConfigLoader,
)
from agent_fabric.application.agents.ports.agent_config_loader import (
    AgentConfigFormat,
)


class FakeValidator:
    def validate(self, configuration):
        if configuration.get("api_version") != "agent-fabric/v1":
            raise ValueError("Invalid schema")
        return configuration


@pytest.fixture
def loader():
    return YAMLJSONAgentConfigLoader(FakeValidator())


def test_load_valid_json(loader):
    content = b'{"api_version": "agent-fabric/v1", "agent": {}}'

    result = loader.load(content, AgentConfigFormat.JSON)

    assert result["api_version"] == "agent-fabric/v1"


def test_load_valid_yaml(loader):
    content = b"""
api_version: agent-fabric/v1
agent:
  name: code-reviewer
"""

    result = loader.load(content, AgentConfigFormat.YAML)

    assert result["agent"]["name"] == "code-reviewer"


def test_reject_json_duplicate_keys(loader):
    content = b'{"api_version": "agent-fabric/v1", "api_version": "other"}'

    with pytest.raises(AgentConfigLoadingError):
        loader.load(content, AgentConfigFormat.JSON)


def test_reject_yaml_duplicate_keys(loader):
    content = b"""
api_version: agent-fabric/v1
api_version: other
"""

    with pytest.raises(AgentConfigLoadingError):
        loader.load(content, AgentConfigFormat.YAML)


def test_reject_yaml_custom_tag(loader):
    content = b"""
api_version: agent-fabric/v1
agent: !!python/object/apply:os.system ["echo unsafe"]
"""

    with pytest.raises(AgentConfigLoadingError):
        loader.load(content, AgentConfigFormat.YAML)


def test_reject_yaml_alias(loader):
    content = b"""
api_version: agent-fabric/v1
defaults: &defaults
  name: reviewer
agent: *defaults
"""

    with pytest.raises(AgentConfigLoadingError):
        loader.load(content, AgentConfigFormat.YAML)


def test_reject_multiple_yaml_documents(loader):
    content = b"""
api_version: agent-fabric/v1
---
api_version: agent-fabric/v1
"""

    with pytest.raises(AgentConfigLoadingError):
        loader.load(content, AgentConfigFormat.YAML)


def test_reject_non_object_root(loader):
    content = b"- one\\n- two"

    with pytest.raises(AgentConfigLoadingError):
        loader.load(content, AgentConfigFormat.YAML)


def test_reject_invalid_utf8(loader):
    with pytest.raises(AgentConfigLoadingError):
        loader.load(b"\\xff\\xfe", AgentConfigFormat.JSON)


def test_reject_oversized_content(loader):
    content = b" " * (256 * 1024 + 1)

    with pytest.raises(AgentConfigLoadingError):
        loader.load(content, AgentConfigFormat.JSON)


def test_reject_json_nan(loader):
    content = b'{"api_version": "agent-fabric/v1", "value": NaN}'

    with pytest.raises(AgentConfigLoadingError):
        loader.load(content, AgentConfigFormat.JSON)


def test_reject_invalid_schema(loader):
    content = b'{"api_version": "unknown/v1"}'

    with pytest.raises(AgentConfigLoadingError):
        loader.load(content, AgentConfigFormat.JSON)


def test_export_json(loader):
    configuration = {
        "api_version": "agent-fabric/v1",
        "agent": {"name": "reviewer"},
    }

    result = loader.export(configuration, AgentConfigFormat.JSON)

    assert '"api_version": "agent-fabric/v1"' in result


def test_export_yaml(loader):
    configuration = {
        "api_version": "agent-fabric/v1",
        "agent": {"name": "reviewer"},
    }

    result = loader.export(configuration, AgentConfigFormat.YAML)

    assert "api_version: agent-fabric/v1" in result
