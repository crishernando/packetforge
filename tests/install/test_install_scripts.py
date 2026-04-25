"""Smoke tests for the bash installer scripts.

These tests run on POSIX hosts only. They invoke the real install /
update / uninstall / run scripts against a temporary ``APP_HOME`` and
assert on the materialized layout.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = REPO_ROOT / "scripts" / "install"

pytestmark = pytest.mark.skipif(os.name != "posix", reason="POSIX-only smoke tests")


def _run(cmd: list[str], env: dict[str, str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    base_env = os.environ.copy()
    base_env.update(env)
    base_env.setdefault("PYTHONPATH", str(REPO_ROOT / "src"))
    return subprocess.run(
        cmd, env=base_env, cwd=str(cwd or REPO_ROOT),
        capture_output=True, text=True, check=False,
    )


def test_install_creates_layout(tmp_path):
    app_home = tmp_path / "ph"
    res = _run(
        ["bash", str(SCRIPTS / "install.sh")],
        {"APP_HOME": str(app_home), "INSTALL_MODE": "copy", "CIMode": "1"},
    )
    assert res.returncode == 0, res.stderr
    assert (app_home / "src").exists()
    assert (app_home / "bin" / "packetforge").is_file()
    record_path = app_home / "config" / "install.json"
    assert record_path.is_file()
    payload = json.loads(record_path.read_text())
    assert payload["mode"] == "copy"
    assert payload["ci"] is True


def test_install_link_mode(tmp_path):
    app_home = tmp_path / "ph"
    res = _run(
        ["bash", str(SCRIPTS / "install.sh")],
        {"APP_HOME": str(app_home), "INSTALL_MODE": "link"},
    )
    assert res.returncode == 0, res.stderr
    src = app_home / "src"
    assert src.is_symlink()
    assert src.resolve() == REPO_ROOT.resolve()


def test_update_is_idempotent(tmp_path):
    app_home = tmp_path / "ph"
    env = {"APP_HOME": str(app_home), "INSTALL_MODE": "copy"}
    assert _run(["bash", str(SCRIPTS / "install.sh")], env).returncode == 0
    res = _run(["bash", str(SCRIPTS / "update.sh")], env)
    assert res.returncode == 0, res.stderr
    assert (app_home / "config" / "install.json").is_file()


def test_uninstall_removes_layout(tmp_path):
    app_home = tmp_path / "ph"
    env = {"APP_HOME": str(app_home), "INSTALL_MODE": "copy"}
    assert _run(["bash", str(SCRIPTS / "install.sh")], env).returncode == 0
    res = _run(["bash", str(SCRIPTS / "uninstall.sh")], env)
    assert res.returncode == 0, res.stderr
    assert not (app_home / "bin").exists()
    assert not (app_home / "src").exists()


def test_uninstall_refuses_without_record(tmp_path):
    app_home = tmp_path / "empty"
    app_home.mkdir()
    res = _run(
        ["bash", str(SCRIPTS / "uninstall.sh")],
        {"APP_HOME": str(app_home)},
    )
    assert res.returncode != 0
    assert "no install record" in (res.stderr + res.stdout)


def test_uninstall_force_overrides(tmp_path):
    app_home = tmp_path / "empty"
    app_home.mkdir()
    res = _run(
        ["bash", str(SCRIPTS / "uninstall.sh"), "--force"],
        {"APP_HOME": str(app_home)},
    )
    assert res.returncode == 0, res.stderr


def test_bootstrap_chains_into_install(tmp_path):
    app_home = tmp_path / "ph"
    res = _run(
        ["bash", str(SCRIPTS / "bootstrap.sh")],
        {"APP_HOME": str(app_home), "INSTALL_MODE": "copy"},
    )
    assert res.returncode == 0, res.stderr
    assert (app_home / "config" / "install.json").is_file()


def test_run_falls_back_to_repo_when_no_install(tmp_path):
    # Point APP_HOME at a fresh empty dir so no launcher is found.
    app_home = tmp_path / "ph"
    res = _run(
        ["bash", str(SCRIPTS / "run.sh"), "--help"],
        {"APP_HOME": str(app_home)},
    )
    # Either the CLI prints help (rc 0) or exits with a usage code; both prove
    # the fallback path executed without crashing.
    assert res.returncode in (0, 1, 2)
    assert "no install detected" in (res.stderr + res.stdout)


def test_install_writes_atomic_record(tmp_path):
    """The record is replaced atomically — no .install-*.json leftovers."""

    app_home = tmp_path / "ph"
    env = {"APP_HOME": str(app_home), "INSTALL_MODE": "copy"}
    assert _run(["bash", str(SCRIPTS / "install.sh")], env).returncode == 0
    config_dir = app_home / "config"
    leftovers = [p.name for p in config_dir.iterdir() if p.name.startswith(".install-")]
    assert leftovers == []
