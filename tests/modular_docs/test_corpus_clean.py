"""Integration: lint the entire docs/modular/ corpus and assert 100% pass."""
from pathlib import Path

import pytest

from packetforge_modular_docs.assembler import assemble
from packetforge_modular_docs.recomposer import audit, build_graph
from packetforge_modular_docs.validator import lint_path

CORPUS = Path(__file__).resolve().parents[2] / "docs" / "modular"


@pytest.mark.skipif(not CORPUS.exists(), reason="corpus not present")
def test_corpus_lint_clean():
    report = lint_path(CORPUS)
    assert report.passed, report.to_dict()
    assert report.files >= 50  # ≥50 files (concepts + procedures + refs + assemblies + snippets)


@pytest.mark.skipif(not CORPUS.exists(), reason="corpus not present")
def test_corpus_audit_clean():
    rep = audit(CORPUS)
    assert rep.orphans == []
    assert rep.broken_xrefs == []


@pytest.mark.skipif(not CORPUS.exists(), reason="corpus not present")
def test_each_assembly_assembles():
    for asm in (CORPUS / "assemblies").glob("assembly-*.adoc"):
        flat = assemble(asm)
        assert flat.strip()
        # The flat output should contain at least one heading-bearing module
        assert "=" in flat


@pytest.mark.skipif(not CORPUS.exists(), reason="corpus not present")
def test_graph_nontrivial():
    g = build_graph(CORPUS)
    assert len(g.nodes) >= 30
    assert len(g.edges) >= 20
