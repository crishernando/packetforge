"""Tests for the closed-loop A/B and feedback layer."""

from __future__ import annotations

from packetforge_opencode.closed_loop import derive_feedback, run_ab
from packetforge_opencode.observability.metrics import MetricsBuffer, MetricSample
from packetforge_opencode.tuning.corpus_runner import CorpusItem


def _runner_factory(success_rate: float, tokens_in=10, tokens_out=10):
    counter = {"n": 0}
    def runner(_p):
        counter["n"] += 1
        ok = (counter["n"] % max(1, int(1 / success_rate))) == 0 if success_rate < 1 else True
        return {"output": "x", "tokens_in": tokens_in, "tokens_out": tokens_out, "ok": ok}
    return runner


def test_run_ab_picks_higher_pass_rate():
    items = [CorpusItem(name=f"i{i}", prompt="p") for i in range(10)]
    a_runner = _runner_factory(1.0)
    b_runner = _runner_factory(0.5)
    result = run_ab(items, runner_a=a_runner, runner_b=b_runner, label_a="A", label_b="B")
    assert result.winner == "A"
    assert result.a.pass_rate > result.b.pass_rate


def test_run_ab_to_dict_serializable():
    items = [CorpusItem(name="i", prompt="p")]
    runner = _runner_factory(1.0)
    res = run_ab(items, runner_a=runner, runner_b=runner)
    d = res.to_dict()
    assert "winner" in d
    assert "a" in d
    assert "b" in d


def test_derive_feedback_low_pass_rate_suggests_change():
    items = [CorpusItem(name="x", prompt="p")]
    runner = lambda _p: {"output": "no", "ok": False, "tokens_in": 1000, "tokens_out": 50}
    from packetforge_opencode.tuning.corpus_runner import run_corpus
    corpus = run_corpus(items * 5, runner)
    metrics = MetricsBuffer()
    metrics.record(MetricSample(name="request.duration_ms", value=20_000))
    fb = derive_feedback(corpus=corpus, metrics=metrics)
    assert fb.pass_rate < 0.7
    assert any("pass rate" in s for s in fb.suggestions)
    assert any("latency" in s for s in fb.suggestions)


def test_derive_feedback_clean_when_healthy():
    items = [CorpusItem(name="x", prompt="p")]
    runner = lambda _p: {"output": "ok", "ok": True, "tokens_in": 100, "tokens_out": 10}
    from packetforge_opencode.tuning.corpus_runner import run_corpus
    corpus = run_corpus(items * 3, runner)
    metrics = MetricsBuffer()
    metrics.record(MetricSample(name="request.duration_ms", value=200))
    fb = derive_feedback(corpus=corpus, metrics=metrics)
    assert fb.pass_rate == 1.0
    assert fb.suggestions == ["no actionable signal; keep current tuning"]
