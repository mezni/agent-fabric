# IAM API

## Base path

`/api/v1/auth`

## Register

`POST /register`

Creates a local user account.

Request:

```json
{
  "email": "user@example.com",
  "display_name": "Example User",
  "password": "StrongPassword123!"
}
```

Success: `202 Accepted`

The account is created with status `PENDING`. Registration does not issue an access token.

Possible errors:
- `409 Conflict`: email already registered.
- `422 Unprocessable Entity`: invalid request.

## Login

`POST /login`

Authenticates a local user and issues a JWT access token.

Request:

```json
{
  "email": "user@example.com",
  "password": "StrongPassword123!"
}
```

Success: `200 OK`

Response:

```json
{
  "access_token": "<access-token>",
  "token_type": "bearer",
  "expires_in": 900
}
```

Possible errors:
- `401 Unauthorized`: invalid credentials or account not active.
- `422 Unprocessable Entity`: invalid request.

## Current identity

`GET /me`

Requires an Authorization Bearer token.

Example:

```http
Authorization: Bearer <access-token>
```

Success: `200 OK`

Response:

```json
{
  "principal_id": "<uuid>",
  "principal_type": "user"
}
```

## Security requirements

- Passwords are hashed with Argon2id.
- Password hashes are stored separately from user profiles.
- Registration does not automatically activate accounts.
- Login does not reveal whether an email exists.
- Access tokens are signed using the configured JWT signing key.
- Access-token expiration is configurable.
- Bearer tokens must not be logged.
- HTTPS is required outside local development.

## Out of scope

- Email ownership verification and account activation.
- Password reset.
- Refresh tokens.
- Token revocation.
- External identity providers.
- Role and permission administration.
- Rate limiting and brute-force protection.

These capabilities will be added in subsequent IAM and security work.

