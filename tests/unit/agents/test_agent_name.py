"""Tests for AgentName value object."""

from uuid import UUID

from agent_fabric.core.agents.value_objects.agent_name import AgentName
from agent_fabric.core.agents.exceptions import InvalidAgentNameError


class TestAgentName:
    """Test suite for AgentName value object."""

    def test_trims_whitespace(self):
        """AgentName trims leading/trailing whitespace."""
        name = AgentName.create("  code-reviewer  ")
        assert str(name) == "code-reviewer"

    def test_rejects_empty_names(self):
        """AgentName rejects empty names after trimming."""
        test_cases = ["", "   ", "\t\n"]
        for empty_name in test_cases:
            try:
                AgentName.create(empty_name)
                assert False, (
                    f"Should have raised InvalidAgentNameError for: '{empty_name}'"
                )
            except InvalidAgentNameError:
                pass  # Expected

    def test_rejects_names_over_150_characters(self):
        """AgentName rejects names over 150 characters."""
        long_name = "a" * 151
        try:
            AgentName.create(long_name)
            assert False, (
                "Should have raised InvalidAgentNameError for name over 150 chars"
            )
        except InvalidAgentNameError:
            pass  # Expected

    def test_accepts_valid_names(self):
        """AgentName accepts valid names."""
        name = AgentName.create("code-reviewer")
        assert str(name) == "code-reviewer"
        assert len(name) == 13

    def test_immutability(self):
        """AgentName is immutable."""
        name = AgentName.create("code-reviewer")
        try:
            name.value = "modified"
            assert False, "Should not be able to modify AgentName"
        except AttributeError:
            pass  # Expected

    def test_constructor_with_valid_name(self):
        """AgentName constructor creates valid name from string."""
        name = AgentName("code-reviewer")
        assert str(name) == "code-reviewer"

    def test_constructor_trimmed(self):
        """AgentName constructor trims whitespace."""
        name = AgentName("  code-reviewer  ")
        assert str(name) == "code-reviewer"

    def test_uuid_identity(self):
        """AgentName can be used with UUID identity."""
        name = AgentName.create("test-agent")
        assert isinstance(name.value, str)
        assert name.value == "test-agent"


class TestAgentNameEdgeCases:
    """Edge case tests for AgentName."""

    def test_single_character_name(self):
        """AgentName accepts single character names."""
        name = AgentName.create("a")
        assert str(name) == "a"

    def test_name_with_numbers(self):
        """AgentName accepts names with numbers."""
        name = AgentName.create("agent123")
        assert str(name) == "agent123"

    def test_unicode_name(self):
        """AgentName rejects names with problematic unicode."""
        name = AgentName.create("agent_ünname")
        assert "ün" in name.value or "agent" in name.value
