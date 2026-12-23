from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from agent_fabric.adapters.authentication import JwtTokenService
from agent_fabric.core.authentication import (
    AccessTokenIssuer,
    AccessTokenVerifier,
    AuthenticatedPrincipal,
    InvalidAccessTokenError,
    PrincipalType,
)


@pytest.fixture
def key_paths(tmp_path):
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=3072,
    )

    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )

    public_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )

    private_path = tmp_path / "private.pem"
    public_path = tmp_path / "public.pem"

    private_path.write_bytes(private_pem)
    public_path.write_bytes(public_pem)

    return private_path, public_path


@pytest.fixture
def token_service(key_paths):
    private_path, public_path = key_paths

    return JwtTokenService(
        private_key_path=private_path,
        public_key_path=public_path,
        issuer="https://agent-fabric.test",
        audience="agent-fabric-api-test",
    )


@pytest.mark.asyncio
async def test_issue_and_verify_user_token(token_service):
    user_id = uuid4()
    principal = AuthenticatedPrincipal.user(user_id)

    token = await token_service.issue(
        principal=principal,
        expires_in_seconds=300,
    )

    verified = await token_service.verify(token)

    assert verified.principal_id == user_id
    assert verified.principal_type == PrincipalType.USER


@pytest.mark.asyncio
async def test_issue_and_verify_service_identity_token(token_service):
    identity_id = uuid4()
    principal = AuthenticatedPrincipal.service_identity(identity_id)

    token = await token_service.issue(
        principal=principal,
        expires_in_seconds=300,
    )

    verified = await token_service.verify(token)

    assert verified.principal_id == identity_id
    assert verified.principal_type == PrincipalType.SERVICE_IDENTITY


@pytest.mark.asyncio
async def test_token_implements_issuer_and_verifier_protocols(token_service):
    assert isinstance(token_service, AccessTokenIssuer)
    assert isinstance(token_service, AccessTokenVerifier)


@pytest.mark.asyncio
async def test_issue_rejects_non_positive_expiration(token_service):
    principal = AuthenticatedPrincipal.user(uuid4())

    with pytest.raises(ValueError):
        await token_service.issue(
            principal=principal,
            expires_in_seconds=0,
        )


@pytest.mark.asyncio
async def test_verify_rejects_empty_token(token_service):
    with pytest.raises(InvalidAccessTokenError):
        await token_service.verify("")


@pytest.mark.asyncio
async def test_verify_rejects_malformed_token(token_service):
    with pytest.raises(InvalidAccessTokenError):
        await token_service.verify("not-a-jwt")


@pytest.mark.asyncio
async def test_verify_rejects_expired_token(token_service, key_paths):
    private_path, _ = key_paths
    private_key = private_path.read_text(encoding="utf-8")

    now = datetime.now(UTC)

    token = jwt.encode(
        {
            "sub": str(uuid4()),
            "principal_type": PrincipalType.USER.value,
            "iss": "https://agent-fabric.test",
            "aud": "agent-fabric-api-test",
            "iat": now - timedelta(minutes=10),
            "exp": now - timedelta(minutes=5),
            "jti": str(uuid4()),
            "token_type": "access",
        },
        private_key,
        algorithm="RS256",
    )

    with pytest.raises(InvalidAccessTokenError):
        await token_service.verify(token)


@pytest.mark.asyncio
async def test_verify_rejects_wrong_issuer(token_service, key_paths):
    private_path, _ = key_paths
    private_key = private_path.read_text(encoding="utf-8")

    now = datetime.now(UTC)

    token = jwt.encode(
        {
            "sub": str(uuid4()),
            "principal_type": PrincipalType.USER.value,
            "iss": "https://untrusted.example.com",
            "aud": "agent-fabric-api-test",
            "iat": now,
            "exp": now + timedelta(minutes=5),
            "jti": str(uuid4()),
            "token_type": "access",
        },
        private_key,
        algorithm="RS256",
    )

    with pytest.raises(InvalidAccessTokenError):
        await token_service.verify(token)


@pytest.mark.asyncio
async def test_verify_rejects_wrong_audience(token_service, key_paths):
    private_path, _ = key_paths
    private_key = private_path.read_text(encoding="utf-8")

    now = datetime.now(UTC)

    token = jwt.encode(
        {
            "sub": str(uuid4()),
            "principal_type": PrincipalType.USER.value,
            "iss": "https://agent-fabric.test",
            "aud": "another-api",
            "iat": now,
            "exp": now + timedelta(minutes=5),
            "jti": str(uuid4()),
            "token_type": "access",
        },
        private_key,
        algorithm="RS256",
    )

    with pytest.raises(InvalidAccessTokenError):
        await token_service.verify(token)


@pytest.mark.asyncio
async def test_verify_rejects_invalid_principal_type(
    token_service,
    key_paths,
):
    private_path, _ = key_paths
    private_key = private_path.read_text(encoding="utf-8")

    now = datetime.now(UTC)

    token = jwt.encode(
        {
            "sub": str(uuid4()),
            "principal_type": "administrator",
            "iss": "https://agent-fabric.test",
            "aud": "agent-fabric-api-test",
            "iat": now,
            "exp": now + timedelta(minutes=5),
            "jti": str(uuid4()),
            "token_type": "access",
        },
        private_key,
        algorithm="RS256",
    )

    with pytest.raises(InvalidAccessTokenError):
        await token_service.verify(token)


@pytest.mark.asyncio
async def test_verify_rejects_invalid_principal_uuid(
    token_service,
    key_paths,
):
    private_path, _ = key_paths
    private_key = private_path.read_text(encoding="utf-8")

    now = datetime.now(UTC)

    token = jwt.encode(
        {
            "sub": "not-a-uuid",
            "principal_type": PrincipalType.USER.value,
            "iss": "https://agent-fabric.test",
            "aud": "agent-fabric-api-test",
            "iat": now,
            "exp": now + timedelta(minutes=5),
            "jti": str(uuid4()),
            "token_type": "access",
        },
        private_key,
        algorithm="RS256",
    )

    with pytest.raises(InvalidAccessTokenError):
        await token_service.verify(token)


@pytest.mark.asyncio
async def test_verify_rejects_wrong_token_type(token_service, key_paths):
    private_path, _ = key_paths
    private_key = private_path.read_text(encoding="utf-8")

    now = datetime.now(UTC)

    token = jwt.encode(
        {
            "sub": str(uuid4()),
            "principal_type": PrincipalType.USER.value,
            "iss": "https://agent-fabric.test",
            "aud": "agent-fabric-api-test",
            "iat": now,
            "exp": now + timedelta(minutes=5),
            "jti": str(uuid4()),
            "token_type": "refresh",
        },
        private_key,
        algorithm="RS256",
    )

    with pytest.raises(InvalidAccessTokenError):
        await token_service.verify(token)


def test_constructor_rejects_missing_private_key(tmp_path):
    public_path = tmp_path / "public.pem"
    public_path.write_text("test", encoding="utf-8")

    with pytest.raises(ValueError):
        JwtTokenService(
            private_key_path=tmp_path / "missing-private.pem",
            public_key_path=public_path,
            issuer="https://agent-fabric.test",
            audience="agent-fabric-api-test",
        )


def test_constructor_rejects_empty_issuer(key_paths):
    private_path, public_path = key_paths

    with pytest.raises(ValueError):
        JwtTokenService(
            private_key_path=private_path,
            public_key_path=public_path,
            issuer=" ",
            audience="agent-fabric-api-test",
        )
