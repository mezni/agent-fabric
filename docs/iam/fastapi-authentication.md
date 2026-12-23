:::writing{variant="document" id="82732"}
# FastAPI Authentication Dependencies

## Purpose

The FastAPI authentication dependencies connect the HTTP request boundary to Agent Fabric's provider-independent authentication contracts.

## Request flow

1. A client sends an HTTP request with an Authorization Bearer header.
2. FastAPI extracts the bearer token.
3. The authentication dependency invokes the AccessTokenVerifier port.
4. The JWT adapter validates the token signature and required claims.
5. The verifier returns an AuthenticatedPrincipal.
6. The protected endpoint receives the validated principal.

## Dependencies

| Dependency | Responsibility |
|---|---|
| `get_access_token_verifier` | Provides the configured token verifier |
| `get_current_principal` | Authenticates a bearer token |
| `get_current_user` | Requires a user principal |
| `get_current_service_identity` | Requires a service identity |

## HTTP behavior

| Condition | HTTP status |
|---|---:|
| Missing bearer token | 401 |
| Invalid or expired token | 401 |
| Valid user or service token | 200, subject to endpoint behavior |
| Wrong principal type | 403 |

## Security requirements

- Never log bearer tokens.
- Never return raw JWT claims unnecessarily.
- Use the Core token-verification contract.
- Do not couple authentication to authorization.
- Keep the JWT signing and verification implementation in the adapter.
- Use HTTPS in deployed environments.
- Keep access-token lifetimes short.
- Treat unexpected verifier configuration or infrastructure failures as server errors, not invalid credentials.

## Future work

- IAM login and token issuance endpoints.
- Refresh-token lifecycle.
- Token revocation and key rotation.
- Authentication rate limiting.
- External OIDC identity providers.

:::
