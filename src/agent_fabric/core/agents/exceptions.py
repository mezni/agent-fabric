"""Exceptions for the Agent Registry domain."""


class AgentDomainError(Exception):
    """Base exception for Agent Registry domain errors."""


class InvalidAgentTransitionError(AgentDomainError):
    """Raised when an invalid agent status transition is attempted."""

    pass


class AgentNotEditableError(AgentDomainError):
    """Raised when trying to edit a non-editable agent."""

    pass


class InvalidAgentNameError(AgentDomainError):
    """Raised when an invalid agent name is provided."""

    pass


class InvalidAgentSlugError(AgentDomainError):
    """Raised when an invalid agent slug is provided."""

    pass


class InvalidAgentDescriptionError(AgentDomainError):
    """Raised when an invalid agent description is provided."""

    pass


class InvalidAgentCapabilityError(AgentDomainError):
    """Raised when an invalid agent capability is provided."""

    pass


class AgentConfigurationValidationError(AgentDomainError):
    """Raised when agent configuration validation fails."""

    pass


class AgentSlugAlreadyExistsError(AgentDomainError):
    """Raised when a slug is already in use within a tenant."""

    pass


class AgentCannotBeArchivedError(AgentDomainError):
    """Raised when trying to archive an agent that cannot be archived."""

    pass


class TenantAccessError(AgentDomainError):
    """Raised when a user attempts to access another tenant's agent."""

    pass
