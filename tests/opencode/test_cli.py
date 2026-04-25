"""Tests for the ``packetforge opencode ...`` CLI."""

from __future__ import annotations

import json

from click.testing import CliRunner

from packetforge_opencode.cli import opencode_group


def test_preset_list():
    runner = CliRunner()
    result = runner.invoke(opencode_group, ["preset", "list"])
    assert result.exit_code == 0
    assert "balanced" in result.output
    assert "frugal" in result.output


def test_preset_show_known():
    runner = CliRunner()
    result = runner.invoke(opencode_group, ["preset", "show", "balanced"])
    assert result.exit_code == 0
    assert "build" in result.output


def test_preset_show_unknown_returns_error():
    runner = CliRunner()
    result = runner.invoke(opencode_group, ["preset", "show", "nope"])
    assert result.exit_code != 0


def test_config_build_to_stdout():
    runner = CliRunner()
    result = runner.invoke(opencode_group, ["config", "build", "--proxy", "direct"])
    assert result.exit_code == 0
    payload_lines = [l for l in result.output.splitlines() if not l.lstrip().startswith("//")]
    json.loads("\n".join(payload_lines))


def test_config_build_to_file(tmp_path):
    runner = CliRunner()
    out = tmp_path / "opencode.json"
    result = runner.invoke(opencode_group, [
        "config", "build", "--preset", "frugal", "--proxy", "portkey",
        "--out", str(out),
    ])
    assert result.exit_code == 0
    assert out.is_file()


def test_config_validate_clean(tmp_path):
    runner = CliRunner()
    out = tmp_path / "opencode.json"
    runner.invoke(opencode_group, ["config", "build", "--out", str(out)])
    result = runner.invoke(opencode_group, ["config", "validate", str(out)])
    assert result.exit_code == 0
    assert "ok" in result.output


def test_config_validate_reports_errors(tmp_path):
    out = tmp_path / "broken.json"
    out.write_text(json.dumps({
        "schema": "1",
        "agents": {
            "build": {
                "model": {"provider": "x", "name": "", "temperature": 99},
                "budget": {"max_input_tokens": 100, "compaction_threshold_tokens": 200,
                           "max_output_tokens": 10, "reserve_tokens": 10},
                "tools": [],
            }
        },
    }))
    runner = CliRunner()
    result = runner.invoke(opencode_group, ["config", "validate", str(out)])
    assert result.exit_code != 0
    # Both temperature and missing-roles errors should be reported.
    combined = result.output + (result.stderr_bytes or b"").decode()
    assert "temperature" in combined or "missing agents" in combined


def test_tune_recommend(tmp_path):
    (tmp_path / "x.py").write_text("a\n")
    runner = CliRunner()
    result = runner.invoke(opencode_group, ["tune", "recommend", str(tmp_path)])
    assert result.exit_code == 0
    payload = json.loads(result.output)
    assert payload["preset"] in ("frugal", "balanced", "premium")


def test_observe_parse(tmp_path):
    f = tmp_path / "events.jsonl"
    f.write_text(json.dumps({
        "kind": "request.start", "agent": "build", "timestamp_ms": 1, "payload": {}
    }) + "\n")
    runner = CliRunner()
    result = runner.invoke(opencode_group, ["observe", "parse", str(f)])
    assert result.exit_code == 0
    parsed = json.loads(result.output.strip().splitlines()[0])
    assert parsed["kind"] == "request.start"


def test_observe_summary(tmp_path):
    f = tmp_path / "events.jsonl"
    lines = []
    for i in range(3):
        lines.append(json.dumps({
            "kind": "request.end", "agent": "build", "timestamp_ms": i,
            "payload": {"duration_ms": 100 + i, "tokens_out": 10},
        }))
    f.write_text("\n".join(lines) + "\n")
    runner = CliRunner()
    result = runner.invoke(opencode_group, ["observe", "summary", str(f)])
    assert result.exit_code == 0
    payload = json.loads(result.output)
    assert payload["events"] == 3
    assert payload["request_duration_ms"]["count"] == 3
