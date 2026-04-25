"""Click-runner-based CLI tests."""

from __future__ import annotations

import json
from pathlib import Path

from click.testing import CliRunner

from packetforge.cli import main as packetforge_main
from packetforge_arch.cli import arch as arch_group


EXAMPLE_DEM = Path(__file__).resolve().parents[3] / "examples" / "arch" / "aerocomposite-cell" / "dem"


def test_arch_help_lists_subcommands():
    runner = CliRunner()
    result = runner.invoke(arch_group, ["--help"])
    assert result.exit_code == 0
    for word in ("init", "validate", "generate", "view", "impact", "trace", "coverage"):
        assert word in result.output


def test_arch_validate_on_example():
    runner = CliRunner()
    result = runner.invoke(
        arch_group, ["validate", "--dem", str(EXAMPLE_DEM)],
        catch_exceptions=False,
    )
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["is_valid"]


def test_arch_view_lists_viewpoints():
    runner = CliRunner()
    result = runner.invoke(arch_group, ["view", "list", "--dem", str(EXAMPLE_DEM)])
    assert result.exit_code == 0
    assert "operational" in result.output


def test_arch_view_renders_operational():
    runner = CliRunner()
    result = runner.invoke(
        arch_group, ["view", "operational", "--dem", str(EXAMPLE_DEM)]
    )
    assert result.exit_code == 0
    assert "Operational" in result.output


def test_arch_validate_gate_cdr_passes():
    runner = CliRunner()
    result = runner.invoke(
        arch_group,
        ["validate", "gate", "CDR", "--dem", str(EXAMPLE_DEM)],
        catch_exceptions=False,
    )
    assert result.exit_code == 0
    assert "PASS" in result.output


def test_arch_init_creates_layout(tmp_path):
    runner = CliRunner()
    result = runner.invoke(arch_group, ["init", "--dem", str(tmp_path / "dem")])
    assert result.exit_code == 0
    assert (tmp_path / "dem" / "requirement").exists()


def test_arch_generate_add(tmp_path):
    runner = CliRunner()
    out = tmp_path / "out"
    result = runner.invoke(
        arch_group,
        ["generate", "add", "--phase", "1", "--dem", str(EXAMPLE_DEM), "--out", str(out)],
    )
    assert result.exit_code == 0, result.output
    assert (out / "ADD.md").exists()


def test_arch_trace_walks_graph():
    runner = CliRunner()
    result = runner.invoke(
        arch_group, ["trace", "--from", "REQ-FUN-001", "--depth", "1",
                     "--dem", str(EXAMPLE_DEM)]
    )
    assert result.exit_code == 0
    assert "REQ-FUN-001" in result.output


def test_arch_coverage_returns_json():
    runner = CliRunner()
    result = runner.invoke(arch_group, ["coverage", "--dem", str(EXAMPLE_DEM)])
    assert result.exit_code == 0
    payload = json.loads(result.output)
    assert "operational" in payload


def test_arch_standards_map():
    runner = CliRunner()
    result = runner.invoke(arch_group, ["standards-map", "--dem", str(EXAMPLE_DEM)])
    assert result.exit_code == 0
    assert "IEC-29148" in result.output


def test_main_cli_includes_arch_subcommand():
    runner = CliRunner()
    result = runner.invoke(packetforge_main, ["arch", "--help"])
    assert result.exit_code == 0
    assert "Architecture description extension" in result.output


def test_arch_add_element_creates_yaml(tmp_path):
    runner = CliRunner()
    init_res = runner.invoke(arch_group, ["init", "--dem", str(tmp_path / "dem")])
    assert init_res.exit_code == 0
    res = runner.invoke(
        arch_group,
        ["add", "element", "--type", "Requirement", "--id", "REQ-NEW",
         "--dem", str(tmp_path / "dem")],
    )
    assert res.exit_code == 0
    assert (tmp_path / "dem" / "requirement" / "REQ-NEW.yaml").exists()
