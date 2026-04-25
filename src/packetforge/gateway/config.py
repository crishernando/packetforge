"""Gateway configuration via pydantic-settings.

Settings come from environment variables prefixed ``PACKETFORGE_``. Defaults
are tuned for the demo: gateway on :8080, internal endpoint at
``http://localhost:9090/infer``.
"""

from __future__ import annotations

from typing import Any

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class GatewaySettings(BaseSettings):
    """Runtime settings for the gateway."""

    model_config = SettingsConfigDict(
        env_prefix="PACKETFORGE_",
        env_file=".env",
        extra="ignore",
        case_sensitive=False,
    )

    # Service
    host: str = "0.0.0.0"
    port: int = 8080
    log_level: str = "info"

    # Internal endpoint
    internal_endpoint: str = "http://localhost:9090/infer"
    internal_timeout_seconds: float = 60.0

    # Model surface
    model_alias: str = "gpt-5.4-mini"
    model_aliases_extra: list[str] = Field(default_factory=lambda: ["packetforge-mini"])

    # Auth — Bearer (always available)
    auth_required: bool = False
    api_keys: list[str] = Field(default_factory=lambda: ["sk-packetforge-dev"])
    hmac_secret: str | None = None
    hmac_header: str = "x-packetforge-signature"

    # Auth — OIDC (optional)
    oidc_enabled: bool = False
    oidc_issuer: str = ""
    oidc_audience: str = ""
    oidc_jwks_path: str = ""

    # Auth — mTLS (optional)
    mtls_enabled: bool = False
    mtls_ca_path: str = ""
    mtls_allowed_cns: list[str] = Field(default_factory=list)

    # Skills (optional, looked up under examples/skills by default)
    skills_dir: str = "examples/skills"

    # Rate limit
    rate_limit_requests_per_minute: int = 60
    rate_limit_burst: int = 10

    # Circuit breaker
    breaker_failure_threshold: int = 5
    breaker_cooldown_seconds: float = 10.0

    # Redaction
    redact_secrets: bool = True
    redaction_patterns: list[str] = Field(
        default_factory=lambda: [
            r"sk-[A-Za-z0-9]{20,}",
            r"AKIA[0-9A-Z]{16}",
            r"ghp_[A-Za-z0-9]{36}",
            r"xoxb-[0-9]{10,}-[0-9]{10,}-[A-Za-z0-9]{24}",
        ]
    )

    # Observability
    enable_request_log: bool = True
    enable_metrics: bool = False

    # CORS
    cors_origins: list[str] = Field(default_factory=lambda: ["*"])

    def to_safe_dict(self) -> dict[str, Any]:
        """Dump for logs without secrets."""
        d = self.model_dump()
        if d.get("hmac_secret"):
            d["hmac_secret"] = "***"
        d["api_keys"] = [f"***{k[-4:]}" for k in self.api_keys]
        return d
