"""Evaluators (graders) for the bounded refinement loop.

An :class:`AcceptanceEvaluator` scores a candidate output in ``[0.0, 1.0]``
and produces feedback text the enrichment step can feed back to the model.

Two ship out-of-the-box:

* :class:`SchemaEvaluator` — 1.0 if validators pass, 0.0 otherwise. Fast,
  deterministic, zero LLM cost.
* :class:`HeuristicEvaluator` — structural rubric (length, sentence count,
  list density, presence of required phrases). Still deterministic.

A :class:`CompositeEvaluator` combines multiple graders with weights.

An LLM-as-judge evaluator is intentionally NOT the default. Users who want
one can subclass :class:`AcceptanceEvaluator` and wire in a model adapter
themselves — see :doc:`/guides/packet-authoring`.
"""

from __future__ import annotations

import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from packetforge.packet.models import TaskPacket
from packetforge.packet.validators import validate_output_against_packet


@dataclass
class EvaluationResult:
    score: float  # in [0, 1]
    passed: bool
    feedback: str
    details: dict[str, object] = field(default_factory=dict)


class AcceptanceEvaluator(ABC):
    """Abstract grader."""

    name: str = "evaluator"

    @abstractmethod
    def evaluate(self, output: str, packet: TaskPacket) -> EvaluationResult:
        """Score ``output`` against ``packet``."""
        raise NotImplementedError


class SchemaEvaluator(AcceptanceEvaluator):
    """Deterministic grader: pass iff ``validate_output_against_packet`` passes."""

    name = "schema"

    def evaluate(self, output: str, packet: TaskPacket) -> EvaluationResult:
        report = validate_output_against_packet(output, packet)
        if report.is_valid:
            return EvaluationResult(1.0, True, "schema and acceptance criteria satisfied")
        fb = "validator errors:\n" + "\n".join(
            f"- [{e.rule} @ {e.path}] {e.message}" for e in report.errors
        )
        return EvaluationResult(
            0.0, False, fb, details={"errors": [e.__dict__ for e in report.errors]}
        )


class HeuristicEvaluator(AcceptanceEvaluator):
    """Structural rubric. Output quality is scored in 0..1.

    * Presence of any required phrases (``must`` items matched as case-insensitive
      substrings): 50 % weight.
    * Length within ``min/max`` if configured: 25 % weight.
    * Absence of ``must_not`` phrases: 25 % weight.
    """

    name = "heuristic"

    def evaluate(self, output: str, packet: TaskPacket) -> EvaluationResult:
        lower = output.lower()
        must = [m for m in packet.constraints.must if m]
        must_not = [m for m in packet.constraints.must_not if m]

        must_score = 1.0
        missing: list[str] = []
        if must:
            hits = sum(1 for m in must if m.lower() in lower)
            must_score = hits / len(must)
            missing = [m for m in must if m.lower() not in lower]

        mn_score = 1.0
        hit_bad: list[str] = []
        if must_not:
            violations = sum(1 for m in must_not if m.lower() in lower)
            mn_score = 1.0 - violations / len(must_not)
            hit_bad = [m for m in must_not if m.lower() in lower]

        max_tokens = packet.constraints.max_output_tokens
        length_score = 1.0
        if max_tokens is not None:
            approx_tokens = max(1, len(output) // 4)
            length_score = (
                1.0
                if approx_tokens <= max_tokens
                else max(0.0, 1 - (approx_tokens - max_tokens) / max_tokens)
            )

        score = 0.5 * must_score + 0.25 * mn_score + 0.25 * length_score
        passed = score >= 0.8 and not hit_bad

        fb_parts: list[str] = []
        if missing:
            fb_parts.append(f"missing required phrases: {missing}")
        if hit_bad:
            fb_parts.append(f"contains forbidden phrases: {hit_bad}")
        if length_score < 1.0:
            fb_parts.append("output longer than max_output_tokens budget")
        if not fb_parts:
            fb_parts.append("heuristic rubric satisfied")

        return EvaluationResult(
            score=score,
            passed=passed,
            feedback="; ".join(fb_parts),
            details={
                "must_score": must_score,
                "must_not_score": mn_score,
                "length_score": length_score,
            },
        )


class CompositeEvaluator(AcceptanceEvaluator):
    """Weighted mean of multiple child evaluators."""

    name = "composite"

    def __init__(self, children: list[tuple[AcceptanceEvaluator, float]]) -> None:
        if not children:
            raise ValueError("CompositeEvaluator needs at least one child")
        self.children = children

    def evaluate(self, output: str, packet: TaskPacket) -> EvaluationResult:
        total_w = sum(w for _, w in self.children)
        if total_w <= 0:
            raise ValueError("CompositeEvaluator weights must sum > 0")
        total = 0.0
        fb: list[str] = []
        details: dict[str, object] = {}
        all_passed = True
        for child, w in self.children:
            r = child.evaluate(output, packet)
            total += r.score * w
            all_passed = all_passed and r.passed
            fb.append(f"{child.name}({r.score:.2f}): {r.feedback}")
            details[child.name] = r.details
        score = total / total_w
        return EvaluationResult(
            score=score,
            passed=all_passed and score >= 0.8,
            feedback=" | ".join(fb),
            details=details,
        )


_WHITESPACE_RE = re.compile(r"\s+")


def approximate_token_count(s: str) -> int:
    """Very rough token estimate (length / 4)."""
    return max(0, len(_WHITESPACE_RE.sub(" ", s)) // 4)
