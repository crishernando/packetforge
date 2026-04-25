"""Per-agent tuning recommender.

Given a repo path and a baseline preset, suggest budget and model
adjustments. ADR-0033.
"""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from packetforge_opencode.config.builder import build_config
from packetforge_opencode.config.models import AgentRole, OpencodeConfig
from packetforge_opencode.tuning.budget import BudgetEstimate, estimate_budget


@dataclass
class Recommendation:
    preset: str
    budget: BudgetEstimate
    overrides: dict[str, dict] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "preset": self.preset,
            "budget": self.budget.to_dict(),
            "overrides": dict(self.overrides),
            "notes": list(self.notes),
        }

    def apply(self) -> OpencodeConfig:
        return build_config(preset=self.preset, overrides=self.overrides)


def recommend(repo_root: Path, *, baseline: str = "balanced") -> Recommendation:
    """Recommend a tuned configuration for the given repo."""

    estimate = estimate_budget(repo_root)
    notes: list[str] = []
    preset = baseline

    if estimate.estimated_input_tokens > 800_000:
        preset = "premium"
        notes.append("very large repo → premium preset")
    elif estimate.estimated_input_tokens < 100_000:
        preset = "frugal"
        notes.append("small repo → frugal preset")

    overrides: dict[str, dict] = {}
    common_budget = {
        "max_input_tokens": estimate.recommended_max_input,
        "compaction_threshold_tokens": estimate.recommended_compaction,
    }
    for role in AgentRole:
        overrides[role.value] = {"budget": dict(common_budget)}

    return Recommendation(preset=preset, budget=estimate, overrides=overrides, notes=notes)
