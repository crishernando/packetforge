"""Build OpencodeConfig instances from presets and overrides."""

from __future__ import annotations

import copy
from typing import Any, Optional

from packetforge_opencode.config.models import (
    AgentRole,
    AgentTuning,
    OpencodeConfig,
    Preset,
    ProviderEndpoint,
)
from packetforge_opencode.config.presets import load_preset


def build_config(
    *,
    preset: str = "balanced",
    provider: Optional[ProviderEndpoint] = None,
    overrides: Optional[dict[str, Any]] = None,
    observability: Optional[dict[str, Any]] = None,
) -> OpencodeConfig:
    """Compose an OpencodeConfig from a named preset plus overrides.

    Overrides are a mapping of role-name -> partial tuning dict; only the
    supplied fields are replaced. This keeps preset evolution decoupled
    from per-team customization.
    """

    base = load_preset(preset)
    agents = {role: copy.deepcopy(t) for role, t in base.agents.items()}
    if overrides:
        for role_name, patch in overrides.items():
            try:
                role = AgentRole(role_name)
            except ValueError as exc:
                raise ValueError(f"unknown agent role: {role_name}") from exc
            if role not in agents:
                raise ValueError(f"role {role_name} not present in preset {preset}")
            _apply_patch(agents[role], patch)
    return OpencodeConfig(
        provider=provider,
        agents=agents,
        observability=dict(observability or {}),
    )


def merge_preset(preset: Preset, overrides: dict[str, Any]) -> Preset:
    """Return a new Preset with the given overrides applied."""

    agents = {role: copy.deepcopy(t) for role, t in preset.agents.items()}
    for role_name, patch in overrides.items():
        role = AgentRole(role_name)
        _apply_patch(agents[role], patch)
    return Preset(name=preset.name + "+overrides", description=preset.description, agents=agents)


def _apply_patch(tuning: AgentTuning, patch: dict[str, Any]) -> None:
    if "model" in patch:
        m = patch["model"]
        if "provider" in m:    tuning.model.provider = m["provider"]
        if "name" in m:        tuning.model.name = m["name"]
        if "temperature" in m: tuning.model.temperature = float(m["temperature"])
        if "top_p" in m:       tuning.model.top_p = float(m["top_p"])
    if "budget" in patch:
        b = patch["budget"]
        for k in ("max_input_tokens", "max_output_tokens",
                  "compaction_threshold_tokens", "reserve_tokens"):
            if k in b:
                setattr(tuning.budget, k, int(b[k]))
        # Re-validate by re-running __post_init__ semantics:
        if tuning.budget.compaction_threshold_tokens >= tuning.budget.max_input_tokens:
            raise ValueError(
                "compaction_threshold_tokens must be < max_input_tokens"
            )
    if "system_prompt_path" in patch:
        tuning.system_prompt_path = patch["system_prompt_path"]
    if "tools" in patch:
        tuning.tools = list(patch["tools"])
