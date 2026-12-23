"""Tests for AgentCapability value object."""

from agent_fabric.core.agents.value_objects.agent_capability import AgentCapability
from agent_fabric.core.agents.exceptions import InvalidAgentCapabilityError


class TestAgentCapability:
    """Test suite for AgentCapability value object."""

    def test_normalizes_case(self):
        """AgentCapability normalizes to lowercase."""
        cap = AgentCapability.create("GITHUB.PULL_REQUEST.READ")
        assert str(cap) == "github.pull_request.read"

    def test_accepts_namespaced_capabilities(self):
        """AgentCapability accepts namespaced capabilities (e.g., 'github.pull_request.read')."""
        cap = AgentCapability.create("github.pull_request.read")
        assert str(cap) == "github.pull_request.read"

    def test_rejects_invalid_formats(self):
        """AgentCapability rejects truly invalid formats.

        Invalid formats include:
        - Empty strings
        - Whitespace only strings
        - Strings starting with a number
        """
        invalid_caps = [
            "",  # empty - rejected
            "   ",  # whitespace only - rejected
            "123github",  # starts with number - rejected
        ]
        for invalid in invalid_caps:
            try:
                AgentCapability.create(invalid)
                assert False, (
                    f"Should have raised InvalidAgentCapabilityError for: '{invalid}'"
                )
            except InvalidAgentCapabilityError:
                pass  # Expected

        # These should be ACCEPTED (valid formats after normalization):
        # Flat lowercase capabilities are valid
        cap = AgentCapability.create("GITHUB")
        assert str(cap) == "github"
        cap = AgentCapability.create("github")
        assert str(cap) == "github"
        # Namespaced capabilities are valid
        cap = AgentCapability.create("github.pull_request.read")
        assert str(cap) == "github.pull_request.read"
        # Flat with underscores is valid (after normalization)
        cap = AgentCapability.create("github_poll")
        assert str(cap) == "github_poll"

    def test_enforces_max_length(self):
        """AgentCapability enforces maximum length (200 chars)."""
        long_cap = "a" * 201
        try:
            AgentCapability.create(long_cap)
            assert False, (
                "Should have raised InvalidAgentCapabilityError for cap over 200 chars"
            )
        except InvalidAgentCapabilityError:
            pass  # Expected

    def test_immutability(self):
        """AgentCapability is immutable."""
        cap = AgentCapability.create("github.pull_request.read")
        try:
            cap.value = "modified"
            assert False, "Should not be able to modify AgentCapability"
        except AttributeError:
            pass  # Expected - frozen dataclass

    def test_uuid_identity(self):
        """AgentCapability can be used with UUID identity."""
        cap = AgentCapability.create("github.pull_request.read")
        assert isinstance(str(cap), str)
        assert "github" in str(cap)


class TestAgentCapabilityEdgeCases:
    """Edge case tests for AgentCapability."""

    def test_flat_capability(self):
        """AgentCapability accepts flat (non-namespaced) capabilities."""
        cap = AgentCapability.create("read")
        assert str(cap) == "read"

    def test_deeply_namespaced(self):
        """AgentCapability accepts deeply namespaced capabilities."""
        cap = AgentCapability.create("github.enterprise.pull_request.read")
        assert str(cap) == "github.enterprise.pull_request.read"

    def test_capitalized_namespace(self):
        """AgentCapability normalizes namespace to lowercase."""
        cap = AgentCapability.create("GitHub.Pull_Request.Read")
        assert str(cap) == "github.pull_request.read"

    def test_multiple_segments(self):
        """AgentCapability accepts multiple namespace segments."""
        cap = AgentCapability.create("aws.s3.get_object")
        assert str(cap) == "aws.s3.get_object"

    def test_single_letter(self):
        """AgentCapability accepts single letter capabilities."""
        cap = AgentCapability.create("r")
        assert str(cap) == "r"
