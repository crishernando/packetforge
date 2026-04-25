"""A/B comparison runner.

Given two configurations and a shared corpus, produce a structured
comparison so the operator can promote the winner.
"""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass

from packetforge_opencode.tuning.corpus_runner import (
    CorpusItem,
    CorpusResult,
    AgentRunner,
    run_corpus,
)


@dataclass
class ABResult:
    label_a: str
    label_b: str
    a: CorpusResult
    b: CorpusResult

    @property
    def winner(self) -> str:
        if self.a.pass_rate > self.b.pass_rate:
            return self.label_a
        if self.b.pass_rate > self.a.pass_rate:
            return self.label_b
        # Tie on pass rate — prefer faster.
        if self.a.duration_s < self.b.duration_s:
            return self.label_a
        if self.b.duration_s < self.a.duration_s:
            return self.label_b
        return "tie"

    def to_dict(self) -> dict:
        return {
            "label_a": self.label_a,
            "label_b": self.label_b,
            "a": self.a.to_dict(),
            "b": self.b.to_dict(),
            "winner": self.winner,
        }


def run_ab(
    items: list[CorpusItem],
    *,
    runner_a: AgentRunner,
    runner_b: AgentRunner,
    label_a: str = "A",
    label_b: str = "B",
) -> ABResult:
    a = run_corpus(items, runner_a)
    b = run_corpus(items, runner_b)
    return ABResult(label_a=label_a, label_b=label_b, a=a, b=b)
