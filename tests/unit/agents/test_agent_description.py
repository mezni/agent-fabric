"""Tests for AgentDescription value object."""

from agent_fabric.core.agents.value_objects.agent_description import AgentDescription
from agent_fabric.core.agents.exceptions import InvalidAgentDescriptionError


class TestAgentDescription:
    """Test suite for AgentDescription value object."""

    def test_trims_whitespace(self):
        """AgentDescription trims leading/trailing whitespace."""
        desc = AgentDescription.create("  Reviews code  ")
        assert str(desc) == "Reviews code"

    def test_accepts_empty_descriptions(self):
        """AgentDescription accepts empty descriptions (zero-length is valid)."""
        desc = AgentDescription.create("")
        assert desc.is_empty
        assert str(desc) == ""

    def test_accepts_whitespace_only(self):
        """AgentDescription accepts whitespace-only descriptions (treated as empty)."""
        desc = AgentDescription.create("   ")
        assert desc.is_empty
        assert str(desc) == ""

    def test_rejects_over_2000_characters(self):
        """AgentDescription rejects descriptions over 2,000 characters."""
        long_desc = "a" * 2001
        try:
            AgentDescription.create(long_desc)
            assert False, (
                "Should have raised InvalidAgentDescriptionError for desc over 2000 chars"
            )
        except InvalidAgentDescriptionError:
            pass  # Expected

    def test_accepts_valid_descriptions(self):
        """AgentDescription accepts valid descriptions."""
        desc = AgentDescription.create("Reviews source code and identifies defects.")
        assert str(desc) == "Reviews source code and identifies defects."
        assert not desc.is_empty

    def test_immutability(self):
        """AgentDescription is immutable."""
        desc = AgentDescription.create("Reviews code")
        try:
            desc.value = "modified"
            assert False, "Should not be able to modify AgentDescription"
        except AttributeError:
            pass  # Expected - frozen dataclass

    def test_uuid_identity(self):
        """AgentDescription can be used with UUID identity."""
        desc = AgentDescription.create("test description")
        assert isinstance(str(desc), str)
        assert "test" in str(desc)


class TestAgentDescriptionEdgeCases:
    """Edge case tests for AgentDescription."""

    def test_single_character_description(self):
        """AgentDescription accepts single character descriptions."""
        desc = AgentDescription.create("a")
        assert str(desc) == "a"

    def test_description_with_special_chars(self):
        """AgentDescription accepts descriptions with special chars."""
        desc = AgentDescription.create("Reviews (code) [security] {maintainability}")
        assert str(desc) == "Reviews (code) [security] {maintainability}"

    def test_description_multiline(self):
        """AgentDescription handles multiline descriptions."""
        desc = AgentDescription.create("Line 1\nLine 2\nLine 3")
        # Multiline should be stored, trimming only removes leading/trailing
        assert "Line 1" in str(desc)
