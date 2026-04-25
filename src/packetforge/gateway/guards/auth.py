"""Pluggable authentication backends.

This module exposes a small :class:`AuthBackend` ``Protocol`` and four
concrete implementations:

* :class:`BearerAuthBackend` — opaque API keys + optional HMAC body signature
* :class:`OIDCAuthBackend`   — RS256 JWT validation via JWKS (issuer + audience)
* :class:`MTLSAuthBackend`   — verify a client certificate from the
  ``X-Client-Cert`` header (PEM, URL-encoded) against a configured CA
* :class:`CompositeAuthBackend` — try a list of backends in order, accept first

A backend ``check`` returns an :class:`AuthDecision`. Backends that depend on
optional libraries (PyJWT, cryptography) raise a clear :class:`ImportError`
when their backend is constructed without the corresponding extra installed.

The legacy ``AuthGuard`` class is preserved as a thin alias for backwards
compatibility — it now delegates to :class:`BearerAuthBackend`.
"""

from __future__ import annotations

import hashlib
import hmac
from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable
from urllib.parse import unquote


@dataclass
class AuthDecision:
    """Result of an authentication check."""

    allowed: bool
    user_id: str
    reason: str = ""
    claims: dict[str, Any] = field(default_factory=dict)
    backend: str = ""

    @classmethod
    def allow(
        cls,
        user: str,
        *,
        claims: dict[str, Any] | None = None,
        backend: str = "",
    ) -> AuthDecision:
        return cls(True, user, "", claims or {}, backend)

    @classmethod
    def deny(cls, reason: str, *, backend: str = "") -> AuthDecision:
        return cls(False, "anonymous", reason, {}, backend)


@dataclass
class AuthRequest:
    """Material extracted from the HTTP request needed by any backend.

    Decoupled from FastAPI so backends are unit-testable in isolation.
    """

    authorization: str | None = None
    signature_header: str | None = None
    client_cert_header: str | None = None
    raw_body: bytes = b""


@runtime_checkable
class AuthBackend(Protocol):
    """Protocol every authentication backend must implement."""

    name: str

    def check(self, req: AuthRequest) -> AuthDecision: ...


# --------------------------------------------------------------------------- #
# Bearer + HMAC
# --------------------------------------------------------------------------- #


def _ct_in(needle: str, haystack: list[str]) -> bool:
    """Constant-time membership check."""
    nb = needle.encode("utf-8")
    found = False
    for h in haystack:
        if hmac.compare_digest(nb, h.encode("utf-8")):
            found = True
    return found


class BearerAuthBackend:
    """Opaque-token bearer auth, with optional HMAC body signature."""

    name = "bearer"

    def __init__(
        self,
        api_keys: list[str],
        *,
        required: bool = False,
        hmac_secret: str | None = None,
        hmac_header: str = "x-packetforge-signature",
    ) -> None:
        self.api_keys = list(api_keys)
        self.required = required
        self.hmac_secret = hmac_secret
        self.hmac_header = hmac_header.lower()

    def check(self, req: AuthRequest) -> AuthDecision:
        user_id = "anonymous"
        if req.authorization:
            if not req.authorization.lower().startswith("bearer "):
                return AuthDecision.deny("missing bearer prefix", backend=self.name)
            key = req.authorization[7:].strip()
            if not _ct_in(key, self.api_keys):
                return AuthDecision.deny("invalid bearer token", backend=self.name)
            user_id = f"key:{key[-4:]}"
        elif self.required:
            return AuthDecision.deny("missing authorization header", backend=self.name)

        if self.hmac_secret:
            if not req.signature_header:
                return AuthDecision.deny("missing signature header", backend=self.name)
            try:
                algo, sig = req.signature_header.split("=", 1)
            except ValueError:
                return AuthDecision.deny("malformed signature header", backend=self.name)
            if algo.lower() != "sha256":
                return AuthDecision.deny(f"unsupported sig algo: {algo}", backend=self.name)
            mac = hmac.new(
                self.hmac_secret.encode("utf-8"), req.raw_body, hashlib.sha256
            ).hexdigest()
            if not hmac.compare_digest(mac, sig.strip()):
                return AuthDecision.deny("invalid signature", backend=self.name)
        return AuthDecision.allow(user_id, backend=self.name)


# --------------------------------------------------------------------------- #
# OIDC / JWT
# --------------------------------------------------------------------------- #


class OIDCAuthBackend:
    """RS256 JWT validation against a JWKS document.

    ``jwks`` is the parsed JSON Web Key Set; ``issuer`` and ``audience`` are
    enforced. Tests use a deterministic in-memory keypair (see fixtures).
    """

    name = "oidc"

    def __init__(
        self,
        *,
        jwks: dict[str, Any],
        issuer: str,
        audience: str,
        algorithms: list[str] | None = None,
        leeway_seconds: int = 30,
    ) -> None:
        try:
            import jwt  # noqa: F401  (PyJWT)
        except ImportError as e:  # pragma: no cover
            raise ImportError(
                "OIDCAuthBackend requires PyJWT. Install with: pip install 'packetforge[auth-oidc]'"
            ) from e
        self.jwks = jwks
        self.issuer = issuer
        self.audience = audience
        self.algorithms = algorithms or ["RS256"]
        self.leeway = leeway_seconds

    def _key_for(self, kid: str | None) -> Any:
        import jwt
        from jwt.algorithms import RSAAlgorithm

        for jwk in self.jwks.get("keys", []):
            if kid is None or jwk.get("kid") == kid:
                return RSAAlgorithm.from_jwk(jwk)  # type: ignore[no-untyped-call]
        raise jwt.PyJWTError(f"kid {kid!r} not in JWKS")

    def check(self, req: AuthRequest) -> AuthDecision:
        import jwt

        if not req.authorization or not req.authorization.lower().startswith("bearer "):
            return AuthDecision.deny("missing bearer token", backend=self.name)
        token = req.authorization[7:].strip()
        try:
            unverified = jwt.get_unverified_header(token)
            key = self._key_for(unverified.get("kid"))
            claims = jwt.decode(
                token,
                key=key,
                algorithms=self.algorithms,
                audience=self.audience,
                issuer=self.issuer,
                leeway=self.leeway,
                options={"require": ["exp", "iat", "iss", "aud", "sub"]},
            )
        except jwt.PyJWTError as e:
            return AuthDecision.deny(f"jwt error: {e}", backend=self.name)
        sub = claims.get("sub", "anonymous")
        return AuthDecision.allow(f"oidc:{sub}", claims=claims, backend=self.name)


# --------------------------------------------------------------------------- #
# mTLS
# --------------------------------------------------------------------------- #


class MTLSAuthBackend:
    """Validate a client certificate forwarded by a TLS-terminating proxy.

    The proxy MUST forward the verified client cert in the ``X-Client-Cert``
    header, URL-encoded PEM. The backend re-validates the cert against the
    configured CA bundle (defense in depth) and extracts ``subject_cn`` /
    ``san_dns`` as principals.
    """

    name = "mtls"

    def __init__(
        self,
        *,
        ca_pem: bytes,
        allowed_cns: list[str] | None = None,
    ) -> None:
        try:
            from cryptography import x509  # noqa: F401
        except ImportError as e:  # pragma: no cover
            raise ImportError(
                "MTLSAuthBackend requires cryptography. "
                "Install with: pip install 'packetforge[auth-mtls]'"
            ) from e
        self.ca_pem = ca_pem
        self.allowed_cns = set(allowed_cns or [])
        self._ca_cert = self._load_ca(ca_pem)

    @staticmethod
    def _load_ca(pem: bytes) -> Any:
        from cryptography import x509

        return x509.load_pem_x509_certificate(pem)

    def check(self, req: AuthRequest) -> AuthDecision:
        from cryptography import x509
        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives.asymmetric import padding

        if not req.client_cert_header:
            return AuthDecision.deny("missing X-Client-Cert header", backend=self.name)
        try:
            pem = unquote(req.client_cert_header).encode("utf-8")
            cert = x509.load_pem_x509_certificate(pem)
        except Exception as e:
            return AuthDecision.deny(f"cert parse error: {e}", backend=self.name)

        # Verify signature against CA public key (RSA/ECDSA covered indirectly).
        try:
            ca_pub = self._ca_cert.public_key()
            ca_pub.verify(  # type: ignore[union-attr]
                cert.signature,
                cert.tbs_certificate_bytes,
                padding.PKCS1v15(),
                cert.signature_hash_algorithm,  # type: ignore[arg-type]
            )
        except InvalidSignature:
            return AuthDecision.deny("cert not signed by CA", backend=self.name)
        except Exception as e:
            return AuthDecision.deny(f"cert verify error: {e}", backend=self.name)

        cn = ""
        try:
            cn_attr = cert.subject.get_attributes_for_oid(x509.NameOID.COMMON_NAME)
            if cn_attr:
                cn = cn_attr[0].value  # type: ignore[assignment]
        except Exception:
            pass
        if self.allowed_cns and cn not in self.allowed_cns:
            return AuthDecision.deny(f"CN {cn!r} not allowed", backend=self.name)
        return AuthDecision.allow(
            f"mtls:{cn or 'unknown'}",
            claims={"subject_cn": cn},
            backend=self.name,
        )


# --------------------------------------------------------------------------- #
# Composite
# --------------------------------------------------------------------------- #


class CompositeAuthBackend:
    """Try each backend in order; first allow wins; last deny is returned."""

    name = "composite"

    def __init__(self, backends: list[AuthBackend]) -> None:
        if not backends:
            raise ValueError("CompositeAuthBackend requires at least one backend")
        self.backends = list(backends)

    def check(self, req: AuthRequest) -> AuthDecision:
        last: AuthDecision | None = None
        for backend in self.backends:
            decision = backend.check(req)
            if decision.allowed:
                return decision
            last = decision
        assert last is not None
        return AuthDecision.deny(f"all backends rejected (last: {last.reason})", backend=self.name)


# --------------------------------------------------------------------------- #
# Back-compat shim
# --------------------------------------------------------------------------- #


class AuthGuard(BearerAuthBackend):
    """Deprecated: use :class:`BearerAuthBackend`. Kept for back-compat."""

    def check(  # type: ignore[override]
        self,
        *args: Any,
        **kwargs: Any,
    ) -> AuthDecision:
        if args and isinstance(args[0], AuthRequest):
            return super().check(args[0])
        # legacy keyword-arg form
        return super().check(
            AuthRequest(
                authorization=kwargs.get("authorization"),
                signature_header=kwargs.get("signature_header"),
                raw_body=kwargs.get("raw_body", b""),
            )
        )


def build_auth_backend(settings: Any) -> AuthBackend:
    """Build the configured composite auth backend from gateway settings.

    Always includes BearerAuthBackend. Optionally adds OIDC and mTLS based on
    settings. The composite returns the first ``allow`` decision.
    """
    backends: list[AuthBackend] = [
        BearerAuthBackend(
            api_keys=settings.api_keys,
            required=settings.auth_required,
            hmac_secret=settings.hmac_secret,
            hmac_header=settings.hmac_header,
        )
    ]
    if getattr(settings, "oidc_enabled", False):
        import json
        from pathlib import Path

        jwks_path = Path(settings.oidc_jwks_path)
        jwks = json.loads(jwks_path.read_text())
        backends.append(
            OIDCAuthBackend(
                jwks=jwks,
                issuer=settings.oidc_issuer,
                audience=settings.oidc_audience,
            )
        )
    if getattr(settings, "mtls_enabled", False):
        from pathlib import Path

        ca_pem = Path(settings.mtls_ca_path).read_bytes()
        backends.append(
            MTLSAuthBackend(
                ca_pem=ca_pem,
                allowed_cns=settings.mtls_allowed_cns or None,
            )
        )
    if len(backends) == 1:
        return backends[0]
    return CompositeAuthBackend(backends)


__all__ = [
    "AuthBackend",
    "AuthDecision",
    "AuthGuard",
    "AuthRequest",
    "BearerAuthBackend",
    "CompositeAuthBackend",
    "MTLSAuthBackend",
    "OIDCAuthBackend",
    "build_auth_backend",
]
