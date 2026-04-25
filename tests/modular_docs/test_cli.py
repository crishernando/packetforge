"""CLI tests via Click testing runner."""
from pathlib import Path

from click.testing import CliRunner

from packetforge_modular_docs.cli import docs_group


CORPUS = Path(__file__).resolve().parents[2] / "docs" / "modular"


def test_lint_command():
    runner = CliRunner()
    res = runner.invoke(docs_group, ["lint", str(CORPUS)])
    assert res.exit_code == 0, res.output


def test_lint_text_format():
    runner = CliRunner()
    res = runner.invoke(docs_group, ["lint", str(CORPUS), "--format", "text"])
    assert "OK" in res.output


def test_lint_json_format():
    runner = CliRunner()
    res = runner.invoke(docs_group, ["lint", str(CORPUS), "--format", "json"])
    import json
    data = json.loads(res.output)
    assert data["passed"] is True


def test_audit_command():
    runner = CliRunner()
    res = runner.invoke(docs_group, ["audit", str(CORPUS)])
    assert res.exit_code == 0
    assert "Orphans: 0" in res.output


def test_graph_mermaid():
    runner = CliRunner()
    res = runner.invoke(docs_group, ["graph", str(CORPUS), "--format", "mermaid"])
    assert res.exit_code == 0
    assert "graph TD" in res.output


def test_graph_dot():
    runner = CliRunner()
    res = runner.invoke(docs_group, ["graph", str(CORPUS), "--format", "dot"])
    assert "digraph" in res.output


def test_stats():
    runner = CliRunner()
    res = runner.invoke(docs_group, ["stats", str(CORPUS)])
    import json
    data = json.loads(res.output)
    assert data["counts"]["concept"] >= 10


def test_new_concept(tmp_path):
    runner = CliRunner()
    res = runner.invoke(docs_group, ["new", "concept", "my-thing", "--out", str(tmp_path)])
    assert res.exit_code == 0
    assert (tmp_path / "con-my-thing.adoc").exists()


def test_new_procedure(tmp_path):
    runner = CliRunner()
    res = runner.invoke(docs_group, ["new", "procedure", "doing-stuff", "--out", str(tmp_path)])
    assert res.exit_code == 0
    p = tmp_path / "proc-doing-stuff.adoc"
    assert p.exists()
    assert "Procedure" in p.read_text()


def test_assemble(tmp_path):
    runner = CliRunner()
    asm = next((CORPUS / "assemblies").glob("assembly-*.adoc"))
    res = runner.invoke(docs_group, ["assemble", str(asm)])
    assert res.exit_code == 0
    assert "=" in res.output
