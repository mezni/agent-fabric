import pytest

from agent_fabric.adapters.agents.validation.agent_config_schema import (
    AgentConfigDocument,
)
from agent_fabric.adapters.agents.validation.validator import (
    PydanticAgentConfigValidator,
)
from agent_fabric.application.agents.ports.agent_config_validator import (
    AgentConfigValidationError,
)


VALID_CONFIG = {
    "api_version": "agent-fabric/v1",
    "agent": {
        "name": "Code Reviewer",
        "slug": "code-reviewer",
        "description": "Reviews source code.",
        "model": {
            "provider": "openai",
            "model": "configured-model",
            "temperature": 0.1,
        },
        "instructions": {
            "system": "Review the provided source code.",
        },
        "capabilities": {
            "tools": [
                "github.pull_request.read",
                "github.repository.read",
            ],
        },
        "execution": {
            "max_iterations": 10,
            "timeout_seconds": 300,
        },
        "security": {
            "approval_required": [],
        },
    },
}


def test_valid_configuration_is_accepted() -> None:
    document = AgentConfigDocument.model_validate(VALID_CONFIG)

    assert document.api_version == "agent-fabric/v1"
    assert document.agent.slug == "code-reviewer"
    assert document.agent.model.provider == "openai"


def test_defaults_are_applied() -> None:
    config = {
        "api_version": "agent-fabric/v1",
        "agent": {
            "name": "Test Agent",
            "slug": "test-agent",
            "model": {
                "provider": "openai",
                "model": "configured-model",
            },
            "instructions": {
                "system": "Follow the supplied instructions.",
            },
        },
    }

    document = AgentConfigDocument.model_validate(config)

    assert document.agent.model.temperature == 0.1
    assert document.agent.execution.max_iterations == 10
    assert document.agent.execution.timeout_seconds == 300
    assert document.agent.capabilities.tools == ()


def test_unsupported_api_version_is_rejected() -> None:
    config = {
        **VALID_CONFIG,
        "api_version": "agent-fabric/v99",
    }

    with pytest.raises(ValueError):
        AgentConfigDocument.model_validate(config)


def test_unknown_fields_are_rejected() -> None:
    config = {
        **VALID_CONFIG,
        "unexpected": "value",
    }

    with pytest.raises(ValueError):
        AgentConfigDocument.model_validate(config)


def test_invalid_slug_is_rejected() -> None:
    config = {
        **VALID_CONFIG,
        "agent": {
            **VALID_CONFIG["agent"],
            "slug": "Invalid Slug!",
        },
    }

    with pytest.raises(ValueError):
        AgentConfigDocument.model_validate(config)


@pytest.mark.parametrize("temperature", [-0.1, 2.1])
def test_temperature_out_of_range_is_rejected(
    temperature: float,
) -> None:
    config = {
        **VALID_CONFIG,
        "agent": {
            **VALID_CONFIG["agent"],
            "model": {
                **VALID_CONFIG["agent"]["model"],
                "temperature": temperature,
            },
        },
    }

    with pytest.raises(ValueError):
        AgentConfigDocument.model_validate(config)


def test_invalid_execution_limits_are_rejected() -> None:
    config = {
        **VALID_CONFIG,
        "agent": {
            **VALID_CONFIG["agent"],
            "execution": {
                "max_iterations": 0,
                "timeout_seconds": 300,
            },
        },
    }

    with pytest.raises(ValueError):
        AgentConfigDocument.model_validate(config)


def test_approval_requirement_must_be_declared() -> None:
    config = {
        **VALID_CONFIG,
        "agent": {
            **VALID_CONFIG["agent"],
            "security": {
                "approval_required": [
                    "github.pull_request.write",
                ],
            },
        },
    }

    with pytest.raises(ValueError):
        AgentConfigDocument.model_validate(config)


def test_credentials_fields_are_rejected() -> None:
    config = {
        **VALID_CONFIG,
        "agent": {
            **VALID_CONFIG["agent"],
            "api_key": "must-not-be-accepted",
        },
    }

    with pytest.raises(ValueError):
        AgentConfigDocument.model_validate(config)


def test_valid_approval_requirement_is_accepted() -> None:
    config = {
        **VALID_CONFIG,
        "agent": {
            **VALID_CONFIG["agent"],
            "capabilities": {
                "tools": [
                    "github.pull_request.read",
                    "github.pull_request.write",
                ],
            },
            "security": {
                "approval_required": [
                    "github.pull_request.write",
                ],
            },
        },
    }

    document = AgentConfigDocument.model_validate(config)

    assert "github.pull_request.write" in document.agent.security.approval_required


def test_validator_returns_normalized_configuration() -> None:
    validator = PydanticAgentConfigValidator()

    result = validator.validate(VALID_CONFIG)

    assert result["api_version"] == "agent-fabric/v1"
    assert result["agent"]["slug"] == "code-reviewer"


def test_validator_raises_application_exception() -> None:
    validator = PydanticAgentConfigValidator()

    invalid_config = {
        **VALID_CONFIG,
        "api_version": "unsupported",
    }

    with pytest.raises(AgentConfigValidationError) as exc_info:
        validator.validate(invalid_config)

    assert exc_info.value.issues
    assert "api_version" in exc_info.value.issues[0]
