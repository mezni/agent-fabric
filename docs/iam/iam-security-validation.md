# IAM Security Validation Documentation

## Overview
This document describes the security test suite for the Agent Fabric IAM (Identity and Access Management) system, covering authentication, authorization, and PostgreSQL integration tests. It serves as the definitive reference for test coverage, execution, and known limitations.

---

## 1. Security Test Coverage

### 1.1 JWT Token Service Tests (`tests/unit/authentication/test_jwt_token_service.py`)
Covers the following security cases:

| Test Case | Expected Result |
|-----------|----------------|
| Valid RS256 token | Principal returned |
| Expired token | Rejected |
| Invalid signature | Rejected |
| Token signed with another key | Rejected |
| Wrong issuer | Rejected |
| Wrong audience | Rejected |
| Missing subject | Rejected |
| Invalid principal UUID | Rejected |
| Invalid principal type | Rejected |
| Wrong token type | Rejected |
| Algorithm other than RS256 | Rejected |
| Token signed with different private key | Rejected |
| Stored hash is not plaintext | Hash value differs and starts with `$argon2id$v=19$` |
| Different hashes generated for same password | Two different Argon2id hashes, both verifiable |
| Wrong password rejected | `verify_password` returns `False` |

### 1.2 Argon2 Password Hasher Tests (`tests/unit/authentication/test_argon2_password_hasher.py`)
Covers the following security cases:

| Test Case | Expected Result |
|-----------|----------------|
| Hash password | Argon2id hash produced |
| Verify correct password | `True` |
| Verify wrong password | `False` |
| Verify malformed hash | `False` or controlled rejection |
| Verify hash from another password | `False` |
| Rehash outdated parameters | May return `True`/`False` without error |
| Rehash current parameters | `False` |
| Password below minimum length | Rejected |
| Password exceeds byte limit | Rejected |
| Password containing Unicode | Correct verification |
| Hash is not plaintext | `password_hash.value != password` |
| Different hashes for same password | `first.value != second.value` |
| Wrong password rejected | `verify_password("DifferentPassword...", hash)` returns `False` |

### 1.3 Authorization Service Tests (`tests/unit/authorization/test_authorization_service.py`)
Covers the following security scenarios:

| Test Case | Expected Result |
|-----------|----------------|
| User cannot use another user's role assignment | `allowed: False` |
| Service identity cannot inherit user's role assignment | `allowed: False`, `reason: NO_ROLE_ASSIGNMENT` |
| User cannot access another tenant's resources | `allowed: False` |
| Tenant role cannot authorize platform operation | `allowed: False` |
| Platform role cannot authorize tenant operations implicitly | `allowed: False` |
| Role without requested permission is denied | `allowed: False` |
| Missing role is denied | `allowed: False`, `reason: NO_ROLE_ASSIGNMENT` |
| Multiple roles: one matching grants permission | `allowed: True` |
| No assignments always means denial | `allowed: False`, `reason: NO_ROLE_ASSIGNMENT` |
| User assignment does not authorize service identity | `allowed: False`, `reason: NO_ROLE_ASSIGNMENT` |

### 1.4 API Security Test Matrix (`tests/unit/api/test_authentication_security.py`)
HTTP status code expectations:

| Scenario | Expected Status |
|----------|----------------|
| Missing bearer token | 401 |
| Invalid bearer token | 401 |
| Expired bearer token | 401 |
| User token on user-only endpoint | 200 |
| Service token on user-only endpoint | 403 |
| User token on service-only endpoint | 403 |
| Registration with invalid email | 422 |
| Registration with short password | 422 |
| Duplicate email | 409 |
| Login with wrong password | 401 |
| Login for pending account | 401 |
| Login for disabled account | 401 |
| `/me` without token | 401 |
| `/me` with valid token | 200 |

### 1.5 Integration Test Suite (`tests/integration/`)
Covers PostgreSQL-backed validation:

1. User and credential persisted together
2. Stored password hash is Argon2id, never plaintext
3. Email uniqueness enforced by PostgreSQL
4. Credential cannot reference nonexistent user
5. Cascade deletion (if policy approved)
6. Failed registration transaction does not leave orphans

### 1.6 Architecture Boundary Tests (`tests/architecture/test_dependency_boundaries.py`)
Static checks:

- **Core must not import**: `fastapi`, `sqlalchemy`, `agent_fabric.api`, `agent_fabric.adapters`
- **Application must not import**: `fastapi`, `sqlalchemy`, `agent_fabric.api`, `agent_fabric.adapters`
- Adapters may import their own dependencies

---

## 2. Execution Order

Tests should be run in the following order:

1. **Unit tests** (fast, no external dependencies):
   ```bash
   uv run pytest tests/unit/identity -v
   uv run pytest tests/unit/authentication -v
   uv run pytest tests/unit/authorization -v
   uv run pytest tests/unit/api -v
   ```

2. **Architecture tests** (static analysis):
   ```bash
   uv run pytest tests/architecture -v
   ```

3. **Integration tests** (requires PostgreSQL):
   ```bash
   # Set up test database first
   export TEST_DATABASE_URL="postgresql+psycopg://agent_fabric:testpassword@localhost:5432/agent_fabric_test"
   
   # Apply migrations
   DATABASE_URL="$TEST_DATABASE_URL" uv run alembic upgrade head
   
   # Run integration tests
   uv run pytest tests/integration -v
   ```

4. **Full test suite**:
   ```bash
   uv run pytest -v
   ```

---

## 3. PostgreSQL Integration Test Configuration

### 3.1 Environment Setup
Create a dedicated test database:

```bash
# Set the environment variable (never commit real passwords to VCS)
export TEST_DATABASE_URL="postgresql+psycopg://agent_fabric:your_test_password@localhost:5432/agent_fabric_test"
```

### 3.2 Apply Migrations
```bash
DATABASE_URL="$TEST_DATABASE_URL" uv run alembic upgrade head
```

### 3.3 Conftest Fixture
The integration test fixture (`tests/integration/conftest.py`) requires:
- `TEST_DATABASE_URL` environment variable
- Dedicated `agent_fabric_test` database
- Migrations already applied

```python
# tests/integration/conftest.py
import os
import pytest
from sqlalchemy.ext.asyncio import (
    async_sessionmaker,
    create_async_engine,
)


@pytest.fixture
async def db_session():
    database_url = os.environ.get("TEST_DATABASE_URL")

    if not database_url:
        pytest.skip("TEST_DATABASE_URL is not configured.")

    if "agent_fabric_test" not in database_url:
        raise RuntimeError(
            "Integration tests require the dedicated agent_fabric_test database."
        )

    engine = create_async_engine(
        database_url,
        pool_pre_ping=True,
    )

    session_factory = async_sessionmaker(
        engine,
        expire_on_commit=False,
        autoflush=False,
    )

    try:
        async with session_factory() as session:
            yield session
    finally:
        await engine.dispose()
```

### 3.3 Running Integration Tests
```bash
# Ensure TEST_DATABASE_URL is exported
export TEST_DATABASE_URL="postgresql+psycopg://agent_fabric:testpassword@localhost:5432/agent_fabric_test"

# Apply migrations
DATABASE_URL="$TEST_DATABASE_URL" uv run alembic upgrade head

# Run tests
uv run pytest tests/integration -v
```

---

## 4. Known Limitations

### 4.1 Token Revocation
- The current RS256 JWT validation is **stateless**
- Disabling a user prevents subsequent logins, but an already-issued token remains valid until expiration
- **Documented limitation**: 15-minute access-token lifetime
- **Future strategy**: Token versioning, denylist, or short-lived tokens with refresh-token rotation

### 4.2 Login Throttling
- No per-account or per-source login throttling implemented
- No progressive delays or temporary lockout
- **Future requirement**: Per-account and per-source login throttling, security audit events for failed attempts, monitoring for credential-stuffing patterns
- **Important**: Do not permanently lock accounts based only on unauthenticated attempts (creates DoS opportunity)

### 4.3 Email Verification
- Registration does **not** automatically activate a user
- **Future workflow**: Email-verification with expiring, single-use verification tokens and audit events

### 4.4 Password Rehash
- When `needs_rehash()` returns `True` after successful verification, the password should be rehashed with current Argon2id parameters
- **To do**: Implement through application service and repository port; never return hash to API

### 4.5 Authorization Enforcement
- Authentication alone must **never** be treated as permission to administer agents, tools, workflows, tenants, or secrets
- **Phase 03+**: Explicit authorization dependencies or application-service checks for protected operations

---

## 5. Outstanding Security Work

### 5.1 Pending Items
- [ ] Implement login throttling and rate limiting
- [ ] Add email verification workflow with single-use tokens
- [ ] Implement password rehash on `needs_rehash()` return
- [ ] Add token revocation mechanism (denylist/versioning)
- [ ] Add security audit events for failed authentication/authorization
- [ ] Implement per-tenant resource isolation in authorization
- [ ] Add monitoring for credential-stuffing patterns

### 5.2 Architecture Hardening
- [ ] Replace static import checks with dedicated dependency rule checker
- [ ] Ensure application layer completely isolates from adapter implementations
- [ ] Add compile-time enforcement of dependency boundaries
- [ ] Document all known limitations and mitigation strategies

---

## 6. How to Execute the Complete IAM Security Test Suite

```bash
# 1. Set up test database
export TEST_DATABASE_URL="postgresql+psycopg://agent_fabric:testpassword@localhost:5432/agent_fabric_test"
DATABASE_URL="$TEST_DATABASE_URL" uv run alembic upgrade head

# 2. Run unit tests (no DB required)
uv run pytest tests/unit/authentication -v
uv run pytest tests/unit/authorization -v
uv run pytest tests/unit/api -v

# 3. Run architecture boundary tests
uv run pytest tests/architecture -v

# 4. Run integration tests (requires PostgreSQL)
uv run pytest tests/integration -v

# 5. Run full suite
uv run pytest -v

# 6. Code quality checks
uv run ruff format src tests database
uv run ruff check src tests database
```

---
*Document generated for Agent Fabric IAM Phase 02 security validation.*