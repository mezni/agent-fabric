# IAM Identity Domain Model

## 1. Overview

Agent Fabric distinguishes between human identities, external
identity-provider identities, and non-human service identities.

## 2. User

Represents a human platform user.

Attributes:
- id
- email
- display_name
- status
- created_at
- updated_at

Statuses:
- pending
- active
- disabled

A user must be active before authentication is permitted.

## 3. External Identity

Associates an external identity-provider principal with an
internal Agent Fabric user.

Attributes:
- id
- user_id
- issuer
- subject
- provider
- created_at

External identity uniqueness is based on issuer + subject.

The subject is treated as an opaque, case-sensitive identifier.

## 4. Service Identity

Represents a non-human principal used by platform integrations
and automation.

Attributes:
- id
- name
- status
- created_at
- updated_at

Credentials are not stored in the Service Identity entity.
Credential management belongs to the security and secrets
infrastructure.

## 5. Email Value Object

Email addresses are normalized to lowercase and validated
for basic structural correctness.

Email ownership verification is handled by authentication
workflows.

## 6. Domain Rules

- Internal identity IDs are UUIDs.
- Timestamps must be timezone-aware.
- User display names cannot be empty.
- Service identity names cannot be empty.
- External identity issuer and subject cannot be empty.
- External identity subjects must preserve their original case.
- Passwords and secret values must never be stored in identity entities.
- Database uniqueness constraints will be introduced with persistence.

## 7. Future Extensions

- Tenant membership.
- Role assignments.
- Credential management.
- Identity-provider synchronization.
- Service identity credential rotation.
