"""Heuristic classifier: markdown content → concept/procedure/reference."""
from __future__ import annotations

import re
from typing import Literal

from packetforge_modular_docs.models import ModuleType


def classify(text: str) -> tuple[ModuleType, float]:
    """Return (type, confidence∈[0,1])."""
    score = {
        ModuleType.CONCEPT: 0.0,
        ModuleType.PROCEDURE: 0.0,
        ModuleType.REFERENCE: 0.0,
    }
    # Procedure cues
    if re.search(r"^\s*\d+\.\s+\S", text, flags=re.MULTILINE):
        score[ModuleType.PROCEDURE] += 2.0
    if re.search(r"\b(install|deploy|configure|run|create|enable|build|publish)\b", text, re.I):
        score[ModuleType.PROCEDURE] += 0.5
    if re.search(r"^#+\s+(prerequisites|procedure|verification|next steps)\b", text, re.I | re.M):
        score[ModuleType.PROCEDURE] += 1.5

    # Reference cues
    table_lines = sum(1 for ln in text.splitlines() if ln.strip().startswith("|"))
    if table_lines >= 4:
        score[ModuleType.REFERENCE] += 1.5
    if re.search(r"\b(schema|environment variable|cli flag|api|endpoint)\b", text, re.I):
        score[ModuleType.REFERENCE] += 0.7

    # Concept cues
    if re.search(r"\b(what is|overview|architecture|philosophy|model)\b", text, re.I):
        score[ModuleType.CONCEPT] += 1.0

    best = max(score, key=score.get)
    total = sum(score.values()) or 1.0
    return best, score[best] / total


__all__ = ["classify"]
