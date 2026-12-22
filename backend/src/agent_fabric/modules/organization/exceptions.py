"""Domain exceptions for the organization module."""


class OrganizationError(Exception):
    """Base exception for organization domain errors."""


class ResourceNotFoundError(OrganizationError):
    """Requested resource does not exist or is not accessible."""


class DuplicateResourceError(OrganizationError):
    """A resource conflicts with an existing resource."""


class InvalidOrganizationOperationError(OrganizationError):
    """An operation violates an organizational business rule."""


class LastWorkspaceOwnerError(InvalidOrganizationOperationError):
    """The last active workspace owner cannot be removed or demoted."""


class InactiveUserError(InvalidOrganizationOperationError):
    """An inactive user cannot be assigned to a workspace."""


class PrivilegedRoleAssignmentError(InvalidOrganizationOperationError):
    """The actor is not allowed to assign the requested role."""


class OrganizationIntegrityError(OrganizationError):
    """A database integrity constraint was violated."""
