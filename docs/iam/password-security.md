# Password Hashing and Credential Security

## 1. Purpose

Agent Fabric supports local user authentication through securely stored
password credentials.

Password hashing is implemented in an infrastructure adapter.
The Core domain defines the PasswordHasher contract.

## 2. Algorithm

The selected algorithm is Argon2id.

Initial parameters:

| Parameter | Value |
|---|---:|
| Memory cost | 65,536 KiB |
| Time cost | 3 |
| Parallelism | 4 |
| Salt length | 16 bytes |
| Hash length | 32 bytes |

Parameters must be benchmarked and reviewed before production deployment.

## 3. Password policy

- Minimum 12 characters.
- Maximum 1,024 UTF-8 bytes.
- No mandatory character composition rules.
- Passwords are not trimmed or normalized.
- Password verification uses the exact supplied password.

## 4. Credential domain model

Credential represents the local password credential of a user.

It contains:

- Credential ID.
- User ID.
- PasswordHash value object.
- Creation timestamp.
- Last update timestamp.

The User entity does not contain plaintext passwords or password hashes.

## 5. PasswordHash

PasswordHash represents an Argon2id PHC-formatted hash.

It is immutable and redacts its value from its string and representation
methods to reduce accidental disclosure.

## 6. PasswordHasher port

The Core defines:

- hash_password
- verify_password
- needs_rehash

The Argon2PasswordHasher adapter implements this contract.

## 7. Security requirements

- Never store plaintext passwords.
- Never log passwords or password hashes.
- Use a unique random salt per hash.
- Use the Argon2id verification implementation.
- Reject malformed hashes.
- Rehash credentials when parameters change.
- Apply online authentication rate limits.
- Use generic authentication errors.
- Protect password-reset operations against account enumeration.
- Keep credential data out of API response schemas.

## 8. Persistence requirements

The future database implementation must enforce one local credential
per user through a unique user_id constraint.

Credential data must be isolated from ordinary user profile responses.

## 9. Future work

- Password reset and recovery.
- Password history.
- Breached-password screening.
- Account lockout and abuse protection.
- Credential persistence.
- Credential authentication application service.
