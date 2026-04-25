"""Derive tuning feedback from a metrics buffer + corpus result.

The feedback report is the closed-loop output: it tells the operator
which knobs to turn next. ADR-0036.
"""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass, field

from packetforge_opencode.observability.metrics import MetricsBuffer
from packetforge_opencode.tuning.corpus_runner import CorpusResult


@dataclass
class FeedbackReport:
    pass_rate: float
    avg_latency_ms: float
    avg_tokens_in: float
    avg_tokens_out: float
    suggestions: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)


def derive_feedback(
    *, corpus: CorpusResult, metrics: MetricsBuffer
) -> FeedbackReport:
    latency = metrics.aggregate("request.duration_ms")
    out = metrics.aggregate("tokens.out")
    pass_rate = corpus.pass_rate
    avg_in = corpus.total_tokens_in / corpus.items if corpus.items else 0.0
    avg_out = corpus.total_tokens_out / corpus.items if corpus.items else 0.0

    suggestions: list[str] = []
    if pass_rate < 0.7:
        suggestions.append(
            "pass rate < 70 % — try a larger model or raise max_output_tokens"
        )
    if latency["avg"] > 15_000:
        suggestions.append(
            "avg latency > 15 s — consider a frugal preset or lower max_output_tokens"
        )
    if avg_in > 64_000:
        suggestions.append(
            "avg input > 64k tokens — lower compaction_threshold_tokens"
        )
    if not suggestions:
        suggestions.append("no actionable signal; keep current tuning")

    return FeedbackReport(
        pass_rate=pass_rate,
        avg_latency_ms=latency["avg"],
        avg_tokens_in=avg_in,
        avg_tokens_out=avg_out,
        suggestions=suggestions,
    )
