"""Config loaders, builders and validators for opencode.json."""

from packetforge_opencode.config.builder import build_config, merge_preset
from packetforge_opencode.config.models import (
    AgentTuning,
    AgentRole,
    ContextBudget,
    ModelDescriptor,
    OpencodeConfig,
    Preset,
    ProviderEndpoint,
)
from packetforge_opencode.config.presets import PRESETS, load_preset
from packetforge_opencode.config.render import render_json, render_jsonc
from packetforge_opencode.config.validators import ValidationError, validate_config

__all__ = [
    "AgentTuning",
    "AgentRole",
    "ContextBudget",
    "ModelDescriptor",
    "OpencodeConfig",
    "Preset",
    "ProviderEndpoint",
    "PRESETS",
    "ValidationError",
    "build_config",
    "load_preset",
    "merge_preset",
    "render_json",
    "render_jsonc",
    "validate_config",
]
