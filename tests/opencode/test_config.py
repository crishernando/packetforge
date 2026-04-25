"""Tests for the opencode config layer."""

from __future__ import annotations

import json

import pytest

from packetforge_opencode.config import (
    PRESETS,
    OpencodeConfig,
    ProviderEndpoint,
    build_config,
    load_preset,
    merge_preset,
    render_json,
    render_jsonc,
    validate_config,
)
from packetforge_opencode.config.models import (
    AgentRole,
    AgentTuning,
    ContextBudget,
    ModelDescriptor,
)


def test_presets_have_canonical_roles():
    for name, preset in PRESETS.items():
        roles = set(preset.agents)
        assert roles == set(AgentRole), f"preset {name} missing roles"


def test_load_preset_unknown():
    with pytest.raises(KeyError):
        load_preset("does-not-exist")


def test_build_config_default_preset():
    cfg = build_config()
    assert isinstance(cfg, OpencodeConfig)
    assert AgentRole.BUILD in cfg.agents


def test_build_config_with_overrides():
    cfg = build_config(
        preset="balanced",
        overrides={"build": {"model": {"name": "alt-model", "temperature": 0.7}}},
    )
    assert cfg.agents[AgentRole.BUILD].model.name == "alt-model"
    assert cfg.agents[AgentRole.BUILD].model.temperature == pytest.approx(0.7)


def test_build_config_unknown_role_raises():
    with pytest.raises(ValueError):
        build_config(overrides={"bogus": {}})


def test_build_config_with_provider():
    p = ProviderEndpoint(name="x", base_url="https://x", api_key_env="X_KEY")
    cfg = build_config(provider=p)
    assert cfg.provider is p


def test_render_json_is_sorted_and_terminated():
    cfg = build_config()
    out = render_json(cfg)
    assert out.endswith("\n")
    parsed = json.loads(out)
    assert "agents" in parsed


def test_render_jsonc_includes_header():
    cfg = build_config()
    out = render_jsonc(cfg, header_comment="hello\nworld")
    assert out.startswith("// hello")
    # Stripping `//` lines must yield valid JSON.
    payload = "\n".join(l for l in out.splitlines() if not l.lstrip().startswith("//"))
    json.loads(payload)


def test_validate_config_passes_for_default():
    assert validate_config(build_config()) == []


def test_validate_config_flags_missing_role():
    cfg = OpencodeConfig(agents={
        AgentRole.BUILD: AgentTuning(
            role=AgentRole.BUILD,
            model=ModelDescriptor(provider="x", name="m"),
        )
    })
    errs = validate_config(cfg)
    assert any("missing agents" in e for e in errs)


def test_validate_config_flags_bad_temperature():
    cfg = build_config()
    cfg.agents[AgentRole.BUILD].model.temperature = 99.0
    errs = validate_config(cfg)
    assert any("temperature" in e for e in errs)


def test_validate_config_flags_compaction_above_input():
    cfg = build_config()
    # Bypass __post_init__ by mutating fields directly.
    cfg.agents[AgentRole.BUILD].budget.compaction_threshold_tokens = 999_999
    errs = validate_config(cfg)
    assert any("compaction_threshold" in e for e in errs)


def test_provider_rejects_non_http():
    with pytest.raises(ValueError):
        ProviderEndpoint(name="x", base_url="ftp://x", api_key_env="K")


def test_provider_unknown_style():
    with pytest.raises(ValueError):
        ProviderEndpoint(name="x", base_url="https://x", api_key_env="K", style="weird")


def test_context_budget_validation():
    with pytest.raises(ValueError):
        ContextBudget(max_input_tokens=100, compaction_threshold_tokens=200)


def test_merge_preset_returns_new_instance():
    base = load_preset("balanced")
    merged = merge_preset(base, {"build": {"model": {"name": "alt"}}})
    assert merged is not base
    assert merged.agents[AgentRole.BUILD].model.name == "alt"
    assert base.agents[AgentRole.BUILD].model.name != "alt"
