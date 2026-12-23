# JWT Authentication

## 1. Purpose

Agent Fabric issues its own JWT access tokens after successful
authentication and identity resolution.

JWT implementation is isolated in the authentication adapter.

## 2. Signing algorithm

The initial implementation uses RS256.

- RSA private key: token signing.
- RSA public key: token verification.

The private key must never be distributed to API clients.

## 3. Token claims

Agent Fabric access tokens contain:

| Claim | Purpose |
|---|---|
| sub | Agent Fabric principal UUID |
| principal_type | user or service_identity |
| iss | Agent Fabric token issuer |
| aud | Intended API audience |
| iat | Issued-at timestamp |
| exp | Expiration timestamp |
| jti | Unique token identifier |
| token_type | access |

## 4. Validation

The verifier validates:

- JWT signature.
- Allowed signing algorithm.
- Issuer.
- Audience.
- Expiration.
- Required claims.
- Principal UUID.
- Principal type.
- Token type.

Invalid tokens are rejected.

## 5. Key management

Local development uses RSA PEM files outside Git.

Production key material must be supplied through the platform's
provider-independent SecretProvider architecture.

Key rotation and key identifiers are future implementation work.

## 6. Token lifetime

The default access-token lifetime is 900 seconds (15 minutes).

The lifetime is configurable.

## 7. Security boundaries

- External identity tokens are not Agent Fabric access tokens.
- Agent Fabric tokens are signed using its own private key.
- The private signing key is not distributed to API consumers.
- Token claims are not a replacement for authorization checks.
- Authentication does not automatically grant tenant access.
- Token revocation and refresh-token lifecycle are not implemented
  in this phase.

## 8. Future work

- Key rotation and key identifiers.
- Token revocation.
- Refresh-token lifecycle.
- Security event audit.
- Production SecretProvider integration.
