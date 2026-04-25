"""Typed dataclasses for OpenCode configuration.

We deliberately mirror OpenCode's ``opencode.json`` schema with strongly
typed Python so that the rest of the package can build, lint and diff
configurations without juggling raw dicts.

Reference: ADR-0033 (per-agent tuning), ADR-0034 (custom provider).
"""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional


class AgentRole(str, Enum):
    """Canonical agent roles supported by packetforge tuning presets."""

    BUILD = "build"
    PLAN = "plan"
    REVIEWER = "reviewer"


@dataclass
class ContextBudget:
    """Per-agent context budget. ADR-0033 §3."""

    max_input_tokens: int = 128_000
    max_output_tokens: int = 8_192
    compaction_threshold_tokens: int = 96_000
    reserve_tokens: int = 4_096

    def __post_init__(self) -> None:
        if self.max_input_tokens <= 0 or self.max_output_tokens <= 0:
            raise ValueError("token budgets must be positive")
        if self.compaction_threshold_tokens >= self.max_input_tokens:
            raise ValueError(
                "compaction_threshold_tokens must be < max_input_tokens"
            )

    def to_dict(self) -> dict[str, Any]:
        return dataclasses.asdict(self)


@dataclass
class ModelDescriptor:
    """A model the agent can call. Maps directly to OpenCode's ``model`` field."""

    provider: str
    name: str
    temperature: float = 0.2
    top_p: float = 1.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "provider": self.provider,
            "name": self.name,
            "temperature": self.temperature,
            "top_p": self.top_p,
        }


@dataclass
class AgentTuning:
    """Tuning for a single agent role. ADR-0033."""

    role: AgentRole
    model: ModelDescriptor
    budget: ContextBudget = field(default_factory=ContextBudget)
    system_prompt_path: Optional[str] = None
    tools: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "role": self.role.value,
            "model": self.model.to_dict(),
            "budget": self.budget.to_dict(),
            "system_prompt_path": self.system_prompt_path,
            "tools": list(self.tools),
        }


@dataclass
class ProviderEndpoint:
    """Custom OpenAI-compatible provider endpoint. ADR-0034."""

    name: str
    base_url: str
    api_key_env: str
    style: str = "openai"  # "openai" | "responses"
    extra_headers: dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.style not in ("openai", "responses"):
            raise ValueError(f"unknown provider style: {self.style!r}")
        if not self.base_url.startswith(("http://", "https://")):
            raise ValueError(f"base_url must be http(s): {self.base_url!r}")

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "base_url": self.base_url,
            "api_key_env": self.api_key_env,
            "style": self.style,
            "extra_headers": dict(self.extra_headers),
        }


@dataclass
class Preset:
    """Named bundle of agent tunings."""

    name: str
    description: str
    agents: dict[AgentRole, AgentTuning]

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "agents": {role.value: t.to_dict() for role, t in self.agents.items()},
        }


@dataclass
class OpencodeConfig:
    """Top-level config rendered to ``opencode.json``."""

    schema_version: str = "1"
    provider: Optional[ProviderEndpoint] = None
    agents: dict[AgentRole, AgentTuning] = field(default_factory=dict)
    observability: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": self.schema_version,
            "provider": self.provider.to_dict() if self.provider else None,
            "agents": {role.value: t.to_dict() for role, t in self.agents.items()},
            "observability": dict(self.observability),
        }
