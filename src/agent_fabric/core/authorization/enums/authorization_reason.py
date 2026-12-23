from enum import StrEnum


class AuthorizationReason(StrEnum):
    PERMISSION_GRANTED = "permission_granted"
    NO_ROLE_ASSIGNMENT = "no_role_assignment"
    ROLE_NOT_FOUND = "role_not_found"
    SCOPE_MISMATCH = "scope_mismatch"
    PERMISSION_NOT_GRANTED = "permission_not_granted"
    INVALID_ROLE_SCOPE = "invalid_role_scope"
