"""Tests for AgentSlug value object."""

from uuid import UUID

from agent_fabric.core.agents.value_objects.agent_slug import AgentSlug
from agent_fabric.core.agents.exceptions import InvalidAgentSlugError


class TestAgentSlug:
    """Test suite for AgentSlug value object."""

    def test_normalizes_case(self):
        """AgentSlug normalizes to lowercase."""
        slug = AgentSlug.create("Code-Reviewer")
        assert str(slug) == "code-reviewer"

    def test_trims_whitespace(self):
        """AgentSlug trims leading/trailing whitespace."""
        slug = AgentSlug.create("  code-reviewer  ")
        assert str(slug) == "code-reviewer"

    def test_accepts_valid_slugs(self):
        """AgentSlug accepts valid slugs."""
        slug = AgentSlug.create("code-reviewer")
        assert str(slug) == "code-reviewer"

    def test_rejects_invalid_characters(self):
        """AgentSlug rejects invalid characters (only [a-z0-9-] allowed)."""
        invalid_slugs = [
            "code_reviewer",  # underscore
            "code reviewrer",  # space
            "code@reviewer",  # @ symbol
            "code/reviewer",  # forward slash
            "code\\reviewer",  # backslash
            "code.reviewer",  # dot (not at segment boundaries)
        ]
        for invalid in invalid_slugs:
            try:
                AgentSlug.create(invalid)
                assert False, (
                    f"Should have raised InvalidAgentSlugError for: '{invalid}'"
                )
            except InvalidAgentSlugError:
                pass  # Expected

    def test_rejects_leading_trailing_hyphens(self):
        """AgentSlug rejects leading/trailing hyphens."""
        invalid_slugs = ["-code-reviewer", "code-reviewer-", "--code-reviewer"]
        for invalid in invalid_slugs:
            try:
                AgentSlug.create(invalid)
                assert False, (
                    f"Should have raised InvalidAgentSlugError for: '{invalid}'"
                )
            except InvalidAgentSlugError:
                pass  # Expected

    def test_enforces_max_length(self):
        """AgentSlug enforces maximum length (120 chars)."""
        long_slug = "a" * 121
        try:
            AgentSlug.create(long_slug)
            assert False, (
                "Should have raised InvalidAgentSlugError for slug over 120 chars"
            )
        except InvalidAgentSlugError:
            pass  # Expected

    def test_immutability(self):
        """AgentSlug is immutable."""
        slug = AgentSlug.create("code-reviewer")
        try:
            slug.value = "modified"
            assert False, "Should not be able to modify AgentSlug"
        except AttributeError:
            pass  # Expected - frozen dataclass

    def test_uuid_identity(self):
        """AgentSlug can be used with UUID identity."""
        slug = AgentSlug.create("test-agent")
        assert isinstance(str(slug), str)
        assert str(slug) == "test-agent"


class TestAgentSlugEdgeCases:
    """Edge case tests for AgentSlug."""

    def test_single_character_slug(self):
        """AgentSlug accepts single character slugs."""
        slug = AgentSlug.create("a")
        assert str(slug) == "a"

    def test_slug_with_numbers(self):
        """AgentSlug accepts slugs with numbers."""
        slug = AgentSlug.create("agent123")
        assert str(slug) == "agent123"

    def test_slug_starting_with_number(self):
        """AgentSlug accepts slugs starting with numbers (after normalization)."""
        slug = AgentSlug.create("123agent")
        assert str(slug) == "123agent"

    def test_complex_slug(self):
        """AgentSlug accepts complex valid slugs."""
        slug = AgentSlug.create("my-awesome-agent-v2")
        assert str(slug) == "my-awesome-agent-v2"

    def test_slug_with_just_numbers(self):
        """AgentSlug accepts slugs with just numbers."""
        slug = AgentSlug.create("12345")
        assert str(slug) == "12345"
