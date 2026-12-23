class TenancyError(Exception):
    """Base exception for tenancy domain errors."""


class TenantNotFoundError(TenancyError):
    pass


class TenantInactiveError(TenancyError):
    pass


class MembershipNotFoundError(TenancyError):
    pass


class MembershipInactiveError(TenancyError):
    pass


class TenantAccessDeniedError(TenancyError):
    pass


class TenantAlreadyExistsError(TenancyError):
    pass


class InvalidTenantTransitionError(Exception):
    pass


class InvalidMembershipTransitionError(Exception):
    pass
