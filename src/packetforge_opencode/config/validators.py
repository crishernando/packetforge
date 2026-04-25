"""Validation rules for OpencodeConfig."""

from __future__ import annotations

from packetforge_opencode.config.models import (
    AgentRole,
    OpencodeConfig,
)


class ValidationError(ValueError):
    """Raised when an OpencodeConfig violates a structural rule."""


def validate_config(config: OpencodeConfig) -> list[str]:
    """Return a list of validation errors. Empty list ⇒ config is valid."""

    errors: list[str] = []

    # All canonical agent roles must be present.
    missing = [r.value for r in AgentRole if r not in config.agents]
    if missing:
        errors.append(f"missing agents for roles: {sorted(missing)}")

    # Each agent must reference a non-empty model name.
    for role, tuning in config.agents.items():
        if not tuning.model.name:
            errors.append(f"agent {role.value} has empty model.name")
        if tuning.model.temperature < 0.0 or tuning.model.temperature > 2.0:
            errors.append(
                f"agent {role.value} temperature out of range "
                f"[0, 2]: {tuning.model.temperature}"
            )
        b = tuning.budget
        if b.max_input_tokens <= 0:
            errors.append(f"agent {role.value} non-positive max_input_tokens")
        if b.compaction_threshold_tokens >= b.max_input_tokens:
            errors.append(
                f"agent {role.value} compaction_threshold_tokens "
                ">= max_input_tokens"
            )

    # Provider sanity.
    if config.provider is not None:
        p = config.provider
        if not p.api_key_env:
            errors.append("provider.api_key_env is empty")
        if not p.base_url.startswith(("http://", "https://")):
            errors.append("provider.base_url must be http(s)")

    return errors


def assert_valid(config: OpencodeConfig) -> None:
    """Validate or raise ``ValidationError`` listing all problems."""

    errs = validate_config(config)
    if errs:
        raise ValidationError("; ".join(errs))
