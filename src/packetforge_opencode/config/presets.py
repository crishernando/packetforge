"""Built-in tuning presets for OpenCode agents.

A preset is a named bundle of `AgentTuning` instances covering the
canonical roles (build, plan, reviewer). ADR-0033.
"""

from __future__ import annotations

from packetforge_opencode.config.models import (
    AgentRole,
    AgentTuning,
    ContextBudget,
    ModelDescriptor,
    Preset,
)


def _balanced() -> Preset:
    return Preset(
        name="balanced",
        description="Sensible defaults for mid-sized repos and mixed workloads.",
        agents={
            AgentRole.BUILD: AgentTuning(
                role=AgentRole.BUILD,
                model=ModelDescriptor(provider="packetforge", name="claude-sonnet-4", temperature=0.2),
                budget=ContextBudget(),
                tools=["read", "edit", "bash", "grep"],
            ),
            AgentRole.PLAN: AgentTuning(
                role=AgentRole.PLAN,
                model=ModelDescriptor(provider="packetforge", name="claude-opus-4", temperature=0.4),
                budget=ContextBudget(max_output_tokens=4096),
                tools=["read", "grep"],
            ),
            AgentRole.REVIEWER: AgentTuning(
                role=AgentRole.REVIEWER,
                model=ModelDescriptor(provider="packetforge", name="claude-sonnet-4", temperature=0.0),
                budget=ContextBudget(max_output_tokens=4096),
                tools=["read", "grep"],
            ),
        },
    )


def _frugal() -> Preset:
    return Preset(
        name="frugal",
        description="Smaller models, tighter budgets — good for big monorepos and CI.",
        agents={
            AgentRole.BUILD: AgentTuning(
                role=AgentRole.BUILD,
                model=ModelDescriptor(provider="packetforge", name="claude-haiku-4", temperature=0.2),
                budget=ContextBudget(max_input_tokens=64_000, compaction_threshold_tokens=48_000),
                tools=["read", "edit", "bash"],
            ),
            AgentRole.PLAN: AgentTuning(
                role=AgentRole.PLAN,
                model=ModelDescriptor(provider="packetforge", name="claude-sonnet-4", temperature=0.3),
                budget=ContextBudget(max_input_tokens=64_000, compaction_threshold_tokens=48_000, max_output_tokens=2048),
                tools=["read"],
            ),
            AgentRole.REVIEWER: AgentTuning(
                role=AgentRole.REVIEWER,
                model=ModelDescriptor(provider="packetforge", name="claude-haiku-4", temperature=0.0),
                budget=ContextBudget(max_input_tokens=64_000, compaction_threshold_tokens=48_000, max_output_tokens=2048),
                tools=["read"],
            ),
        },
    )


def _premium() -> Preset:
    return Preset(
        name="premium",
        description="Largest models, generous budgets — for hard architecture work.",
        agents={
            AgentRole.BUILD: AgentTuning(
                role=AgentRole.BUILD,
                model=ModelDescriptor(provider="packetforge", name="claude-opus-4", temperature=0.2),
                budget=ContextBudget(max_input_tokens=200_000, compaction_threshold_tokens=160_000, max_output_tokens=16_384),
                tools=["read", "edit", "bash", "grep"],
            ),
            AgentRole.PLAN: AgentTuning(
                role=AgentRole.PLAN,
                model=ModelDescriptor(provider="packetforge", name="claude-opus-4", temperature=0.4),
                budget=ContextBudget(max_input_tokens=200_000, compaction_threshold_tokens=160_000, max_output_tokens=8192),
                tools=["read", "grep"],
            ),
            AgentRole.REVIEWER: AgentTuning(
                role=AgentRole.REVIEWER,
                model=ModelDescriptor(provider="packetforge", name="claude-opus-4", temperature=0.0),
                budget=ContextBudget(max_input_tokens=200_000, compaction_threshold_tokens=160_000, max_output_tokens=8192),
                tools=["read", "grep"],
            ),
        },
    )


PRESETS: dict[str, Preset] = {
    "balanced": _balanced(),
    "frugal": _frugal(),
    "premium": _premium(),
}


def load_preset(name: str) -> Preset:
    """Look up a preset by name, raising KeyError if unknown."""

    if name not in PRESETS:
        raise KeyError(
            f"unknown preset {name!r}; available: {sorted(PRESETS)}"
        )
    return PRESETS[name]
