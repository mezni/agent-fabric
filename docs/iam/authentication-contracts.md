# Authentication Contracts

## 1. Purpose

This document defines the provider-independent authentication contracts
for Agent Fabric.

The purpose is to isolate the Core domain from authentication providers,
token formats, and implementation-specific security libraries.

## 2. Authentication methods

Supported authentication methods:

- LOCAL
- OIDC
- SAML
- SERVICE

LOCAL represents local user credential authentication.

OIDC and SAML represent external identity-provider authentication.

SERVICE represents authentication by a service identity.

## 3. Identity Claims

IdentityClaims represents verified identity information received from
an external identity provider.

It contains:

- Issuer
- Subject
- Provider type
- Issued-at timestamp
- Expiration timestamp
- Optional email
- Optional display name
- Email verification status

The claims object must only be created after successful provider-specific
token validation.

The external identity key remains issuer + subject.

## 4. Authenticated Principal

AuthenticatedPrincipal represents an Agent Fabric security principal.

Supported types:

- USER
- SERVICE_IDENTITY

The principal identifier references the corresponding IAM domain entity.

Roles and permissions are deliberately excluded. Authentication and
authorization are separate responsibilities.

## 5. Authentication Result

AuthenticationResult represents successful authentication.

It contains:

- Authenticated principal
- Authentication method
- Authentication timestamp
- Optional verified external identity claims

## 6. Core Ports

### IdentityProvider

Validates external identity tokens and returns verified IdentityClaims.

Implementations may include:

- Entra ID adapter
- Generic OIDC adapter
- SAML adapter

### CredentialAuthenticator

Verifies local user credentials.

The implementation must never expose password hashes or log plaintext
credentials.

### AccessTokenIssuer

Issues Agent Fabric access tokens for authenticated principals.

### AccessTokenVerifier

Validates Agent Fabric access tokens and returns the authenticated
principal.

## 7. Token boundary

Agent Fabric distinguishes:

1. External identity tokens issued by an external identity provider.
2. Agent Fabric access tokens issued by Agent Fabric.

External tokens must be validated by the corresponding identity provider
adapter before identity resolution.

Agent Fabric must not blindly forward external identity tokens as
application access tokens.

## 8. Security requirements

- Validate external token signatures and algorithms.
- Validate issuer and audience.
- Validate expiration and relevant time claims.
- Do not trust decoded but unverified token payloads.
- Do not log passwords, access tokens, or secrets.
- Do not expose password hashes through domain objects or API responses.
- Keep provider-specific implementation outside Core.
- Keep authorization separate from authentication.
- Use explicit identity mapping based on issuer and subject.

## 9. Implementation boundaries

This step defines contracts only.

It does not implement:

- Password hashing.
- JWT issuance or verification.
- OIDC authorization-code flow.
- SAML assertions.
- User registration or account recovery.
- Authentication API endpoints.
