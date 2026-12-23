from enum import StrEnum


class IdentityProviderType(StrEnum):
    OIDC = "oidc"
    SAML = "saml"
