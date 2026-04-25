"""AuthBackend — Bearer, OIDC, mTLS, Composite (positive AND negative)."""

from __future__ import annotations

import time

from packetforge.gateway.guards.auth import (
    AuthRequest,
    BearerAuthBackend,
    CompositeAuthBackend,
    MTLSAuthBackend,
    OIDCAuthBackend,
)

# --------------------------------------------------------------------------- #
# Bearer
# --------------------------------------------------------------------------- #


def test_bearer_allows_known_key():
    b = BearerAuthBackend(["sk-good"])
    d = b.check(AuthRequest(authorization="Bearer sk-good"))
    assert d.allowed and d.user_id.startswith("key:")


def test_bearer_denies_unknown_key():
    b = BearerAuthBackend(["sk-good"])
    d = b.check(AuthRequest(authorization="Bearer sk-bad"))
    assert not d.allowed and "invalid" in d.reason


def test_bearer_required_no_header():
    b = BearerAuthBackend(["sk-good"], required=True)
    d = b.check(AuthRequest(authorization=None))
    assert not d.allowed


def test_bearer_hmac_valid_and_invalid():
    import hashlib
    import hmac

    b = BearerAuthBackend(["sk-x"], hmac_secret="topsecret")
    body = b'{"hello": "world"}'
    sig = hmac.new(b"topsecret", body, hashlib.sha256).hexdigest()
    ok = b.check(
        AuthRequest(
            authorization="Bearer sk-x",
            signature_header=f"sha256={sig}",
            raw_body=body,
        )
    )
    assert ok.allowed
    bad = b.check(
        AuthRequest(
            authorization="Bearer sk-x",
            signature_header="sha256=00",
            raw_body=body,
        )
    )
    assert not bad.allowed


# --------------------------------------------------------------------------- #
# OIDC
# --------------------------------------------------------------------------- #


def test_oidc_accepts_valid_jwt(rsa_jwks, make_jwt):
    backend = OIDCAuthBackend(jwks=rsa_jwks, issuer="https://issuer.test/", audience="packetforge")
    token = make_jwt()
    d = backend.check(AuthRequest(authorization=f"Bearer {token}"))
    assert d.allowed and d.user_id == "oidc:user-123"
    assert d.claims["iss"] == "https://issuer.test/"


def test_oidc_rejects_wrong_audience(rsa_jwks, make_jwt):
    backend = OIDCAuthBackend(jwks=rsa_jwks, issuer="https://issuer.test/", audience="packetforge")
    token = make_jwt(aud="other")
    d = backend.check(AuthRequest(authorization=f"Bearer {token}"))
    assert not d.allowed and "jwt error" in d.reason


def test_oidc_rejects_expired(rsa_jwks, make_jwt):
    backend = OIDCAuthBackend(jwks=rsa_jwks, issuer="https://issuer.test/", audience="packetforge")
    token = make_jwt(exp=int(time.time()) - 3600, iat=int(time.time()) - 7200)
    d = backend.check(AuthRequest(authorization=f"Bearer {token}"))
    assert not d.allowed


def test_oidc_rejects_missing_bearer(rsa_jwks):
    backend = OIDCAuthBackend(jwks=rsa_jwks, issuer="i", audience="a")
    assert not backend.check(AuthRequest(authorization=None)).allowed


# --------------------------------------------------------------------------- #
# mTLS
# --------------------------------------------------------------------------- #


def test_mtls_allows_signed_leaf(self_signed_ca, client_cert_pem):
    from urllib.parse import quote

    backend = MTLSAuthBackend(ca_pem=self_signed_ca["pem"])
    pem = client_cert_pem("client-007")
    d = backend.check(AuthRequest(client_cert_header=quote(pem.decode())))
    assert d.allowed and d.user_id == "mtls:client-007"


def test_mtls_denies_unsigned_cert(self_signed_ca):
    """A self-issued cert NOT signed by our CA must be rejected."""
    import datetime
    from urllib.parse import quote

    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.x509.oid import NameOID

    rogue_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "rogue")])
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(rogue_key.public_key())
        .serial_number(99)
        .not_valid_before(datetime.datetime.now(datetime.UTC) - datetime.timedelta(days=1))
        .not_valid_after(datetime.datetime.now(datetime.UTC) + datetime.timedelta(days=10))
        .sign(private_key=rogue_key, algorithm=hashes.SHA256())
    )
    pem = cert.public_bytes(serialization.Encoding.PEM)

    backend = MTLSAuthBackend(ca_pem=self_signed_ca["pem"])
    d = backend.check(AuthRequest(client_cert_header=quote(pem.decode())))
    assert not d.allowed


def test_mtls_rejects_disallowed_cn(self_signed_ca, client_cert_pem):
    from urllib.parse import quote

    backend = MTLSAuthBackend(ca_pem=self_signed_ca["pem"], allowed_cns=["only-this"])
    d = backend.check(AuthRequest(client_cert_header=quote(client_cert_pem("other-cn").decode())))
    assert not d.allowed


# --------------------------------------------------------------------------- #
# Composite
# --------------------------------------------------------------------------- #


def test_composite_first_allow_wins():
    a = BearerAuthBackend(["sk-a"])
    b = BearerAuthBackend(["sk-b"])
    c = CompositeAuthBackend([a, b])
    assert c.check(AuthRequest(authorization="Bearer sk-b")).allowed


def test_composite_all_deny_returns_deny():
    a = BearerAuthBackend(["sk-a"])
    b = BearerAuthBackend(["sk-b"])
    c = CompositeAuthBackend([a, b])
    d = c.check(AuthRequest(authorization="Bearer wrong"))
    assert not d.allowed
