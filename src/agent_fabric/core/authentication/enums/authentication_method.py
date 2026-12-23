from enum import StrEnum


class AuthenticationMethod(StrEnum):
    LOCAL = "local"
    OIDC = "oidc"
    SAML = "saml"
    SERVICE = "service"
