"""Run a tuning corpus against an agent and collect outcomes.

This module is intentionally I/O-free: it accepts a callable (the
"agent") and a list of prompts, then aggregates structured results.
The CLI wires this up to a real agent runner; tests pass a fake.
"""

from __future__ import annotations

import dataclasses
import time
from dataclasses import dataclass, field
from typing import Callable

# An agent runner takes a prompt and returns a dict with at least
# {"output": str, "tokens_in": int, "tokens_out": int, "ok": bool}.
AgentRunner = Callable[[str], dict]


@dataclass
class CorpusItem:
    name: str
    prompt: str
    expected_substring: str | None = None


@dataclass
class CorpusResult:
    items: int
    passed: int
    failed: int
    duration_s: float
    total_tokens_in: int
    total_tokens_out: int
    failures: list[str] = field(default_factory=list)

    @property
    def pass_rate(self) -> float:
        return self.passed / self.items if self.items else 0.0

    def to_dict(self) -> dict:
        d = dataclasses.asdict(self)
        d["pass_rate"] = self.pass_rate
        return d


def run_corpus(items: list[CorpusItem], runner: AgentRunner) -> CorpusResult:
    """Execute every item against the runner and aggregate results."""

    passed = 0
    failed = 0
    failures: list[str] = []
    total_in = 0
    total_out = 0
    start = time.monotonic()
    for item in items:
        try:
            result = runner(item.prompt)
        except Exception as exc:  # noqa: BLE001 — corpus runs must never crash
            failed += 1
            failures.append(f"{item.name}: runner crashed: {exc}")
            continue
        total_in += int(result.get("tokens_in", 0))
        total_out += int(result.get("tokens_out", 0))
        ok = bool(result.get("ok", False))
        if ok and item.expected_substring:
            ok = item.expected_substring in str(result.get("output", ""))
        if ok:
            passed += 1
        else:
            failed += 1
            failures.append(f"{item.name}: {result.get('error', 'expectation not met')}")
    duration = time.monotonic() - start
    return CorpusResult(
        items=len(items),
        passed=passed,
        failed=failed,
        duration_s=duration,
        total_tokens_in=total_in,
        total_tokens_out=total_out,
        failures=failures,
    )
