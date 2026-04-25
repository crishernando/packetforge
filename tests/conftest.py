"""Shared pytest fixtures for packetforge.

Notable fixtures:

* ``mock_app`` / ``mock_client``: in-process mock internal endpoint via ASGI.
* ``gateway_app`` / ``gateway_client``: gateway wired to the in-process mock.
* ``rsa_keypair`` / ``rsa_jwks``: deterministic RSA keypair + JWKS for OIDC tests.
* ``self_signed_ca`` / ``client_cert_pem``: mTLS test certs (CA + leaf).
"""

from __future__ import annotations

import time
from collections.abc import AsyncIterator
from pathlib import Path

import httpx
import pytest

from packetforge.gateway.app import build_app
from packetforge.gateway.config import GatewaySettings
from packetforge.mock_internal.server import build_mock_app

ROOT = Path(__file__).resolve().parent.parent


# --------------------------------------------------------------------------- #
# In-process apps
# --------------------------------------------------------------------------- #


@pytest.fixture
def mock_app():
    return build_mock_app()


@pytest.fixture
async def mock_client(mock_app) -> AsyncIterator[httpx.AsyncClient]:
    transport = httpx.ASGITransport(app=mock_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://mock", timeout=10.0) as c:
        yield c


@pytest.fixture
def gateway_settings(tmp_path) -> GatewaySettings:
    skills_src = ROOT / "examples" / "skills"
    return GatewaySettings(
        internal_endpoint="http://mock/infer",
        skills_dir=str(skills_src),
        api_keys=["sk-test-key"],
        auth_required=False,
        # Register short test model aliases used by integration/contract/regression tests.
        model_aliases_extra=["packetforge-mini", "m", "packetforge-test"],
    )


@pytest.fixture
async def gateway_app(gateway_settings, mock_client):
    return build_app(gateway_settings, http_client=mock_client)


@pytest.fixture
async def gateway_client(gateway_app) -> AsyncIterator[httpx.AsyncClient]:
    transport = httpx.ASGITransport(app=gateway_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://gw", timeout=10.0) as c:
        yield c


# --------------------------------------------------------------------------- #
# OIDC / JWT fixtures
# --------------------------------------------------------------------------- #


@pytest.fixture(scope="session")
def rsa_keypair():
    from cryptography.hazmat.primitives.asymmetric import rsa

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return key


@pytest.fixture(scope="session")
def rsa_jwks(rsa_keypair):
    """JWKS document for the test keypair."""
    import base64

    pub = rsa_keypair.public_key().public_numbers()

    def b64u(n: int) -> str:
        b = n.to_bytes((n.bit_length() + 7) // 8, "big")
        return base64.urlsafe_b64encode(b).rstrip(b"=").decode()

    return {
        "keys": [
            {
                "kty": "RSA",
                "kid": "test-key-1",
                "use": "sig",
                "alg": "RS256",
                "n": b64u(pub.n),
                "e": b64u(pub.e),
            }
        ]
    }


@pytest.fixture
def make_jwt(rsa_keypair):
    """Factory: produce a signed RS256 JWT with given claims overrides."""
    import jwt
    from cryptography.hazmat.primitives import serialization

    pem = rsa_keypair.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )

    def _make(**overrides):
        now = int(time.time())
        claims = {
            "iss": "https://issuer.test/",
            "aud": "packetforge",
            "sub": "user-123",
            "iat": now,
            "exp": now + 3600,
            **overrides,
        }
        return jwt.encode(claims, pem, algorithm="RS256", headers={"kid": "test-key-1"})

    return _make


# --------------------------------------------------------------------------- #
# mTLS fixtures
# --------------------------------------------------------------------------- #


@pytest.fixture(scope="session")
def self_signed_ca():
    """Generate an in-memory self-signed CA cert + private key."""
    import datetime

    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.x509.oid import NameOID

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "packetforge-test-ca")])
    builder = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(1)
        .not_valid_before(datetime.datetime.now(datetime.UTC) - datetime.timedelta(days=1))
        .not_valid_after(datetime.datetime.now(datetime.UTC) + datetime.timedelta(days=365))
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
    )
    cert = builder.sign(private_key=key, algorithm=hashes.SHA256())
    pem = cert.public_bytes(serialization.Encoding.PEM)
    return {"cert": cert, "key": key, "pem": pem}


@pytest.fixture
def client_cert_pem(self_signed_ca):
    """Issue a leaf cert signed by the test CA."""
    import datetime

    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.x509.oid import NameOID

    leaf_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

    def issue(cn: str = "client-1") -> bytes:
        builder = (
            x509.CertificateBuilder()
            .subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn)]))
            .issuer_name(self_signed_ca["cert"].subject)
            .public_key(leaf_key.public_key())
            .serial_number(2)
            .not_valid_before(datetime.datetime.now(datetime.UTC) - datetime.timedelta(days=1))
            .not_valid_after(datetime.datetime.now(datetime.UTC) + datetime.timedelta(days=30))
            .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        )
        cert = builder.sign(private_key=self_signed_ca["key"], algorithm=hashes.SHA256())
        return cert.public_bytes(serialization.Encoding.PEM)

    return issue
