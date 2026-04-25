"""Tests for the tuning recommender, budget and corpus runner."""

from __future__ import annotations

from pathlib import Path

import pytest

from packetforge_opencode.tuning import recommend
from packetforge_opencode.tuning.budget import (
    BudgetEstimate,
    estimate_budget,
)
from packetforge_opencode.tuning.corpus_runner import CorpusItem, run_corpus


def test_estimate_budget_on_tmp_repo(tmp_path):
    (tmp_path / "a.py").write_text("print('hi')\n" * 100)
    (tmp_path / "b.py").write_text("x = 1\n" * 50)
    est = estimate_budget(tmp_path)
    assert isinstance(est, BudgetEstimate)
    assert est.files_scanned == 2
    assert est.lines_scanned == 150
    assert est.recommended_max_input >= 64_000
    assert est.recommended_compaction < est.recommended_max_input


def test_estimate_budget_skips_node_modules(tmp_path):
    (tmp_path / "ok.py").write_text("a\n")
    nm = tmp_path / "node_modules" / "pkg"
    nm.mkdir(parents=True)
    (nm / "junk.js").write_text("z\n")
    est = estimate_budget(tmp_path)
    assert est.files_scanned == 1


def test_recommend_small_repo_picks_frugal(tmp_path):
    (tmp_path / "x.py").write_text("a\n")
    rec = recommend(tmp_path)
    assert rec.preset == "frugal"
    assert any("small repo" in n for n in rec.notes)


def test_recommend_overrides_cover_every_role(tmp_path):
    (tmp_path / "x.py").write_text("a\n")
    rec = recommend(tmp_path)
    assert set(rec.overrides) == {"build", "plan", "reviewer"}


def test_recommend_apply_returns_valid_config(tmp_path):
    (tmp_path / "x.py").write_text("a\n")
    rec = recommend(tmp_path)
    cfg = rec.apply()
    # Sanity: budgets reflect override.
    for tuning in cfg.agents.values():
        assert tuning.budget.max_input_tokens == rec.budget.recommended_max_input


def test_run_corpus_passes_when_runner_returns_ok():
    items = [CorpusItem(name=f"i{i}", prompt="p", expected_substring="ok")
             for i in range(3)]
    runner = lambda _p: {"output": "ok!", "tokens_in": 10, "tokens_out": 5, "ok": True}
    result = run_corpus(items, runner)
    assert result.passed == 3
    assert result.failed == 0
    assert result.pass_rate == 1.0
    assert result.total_tokens_in == 30


def test_run_corpus_records_failures():
    items = [CorpusItem(name="bad", prompt="p", expected_substring="never")]
    runner = lambda _p: {"output": "definitely not", "tokens_in": 0, "tokens_out": 0, "ok": True}
    result = run_corpus(items, runner)
    assert result.failed == 1
    assert any("bad" in f for f in result.failures)


def test_run_corpus_handles_runner_exception():
    items = [CorpusItem(name="boom", prompt="p")]
    def crashing(_p):
        raise RuntimeError("bang")
    result = run_corpus(items, crashing)
    assert result.failed == 1
    assert "boom" in result.failures[0]
