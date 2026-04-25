"""Unit tests for packetforge.install.home_anchor.

These tests cover the cross-platform contract that both the bash and the
PowerShell installers depend on. Tests that rely on POSIX symlinks are
gated behind ``os.name == 'posix'``.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from packetforge.install import home_anchor as ha


# ----- default_app_home / resolve_app_home --------------------------------


def test_default_app_home_uses_dotpacketforge():
    home = ha.default_app_home()
    assert home.name == ".packetforge"
    assert home.parent == Path.home()


def test_resolve_app_home_uses_default_when_unset(monkeypatch):
    monkeypatch.delenv("APP_HOME", raising=False)
    assert ha.resolve_app_home() == ha.default_app_home()


def test_resolve_app_home_uses_env_when_set(tmp_path, monkeypatch):
    target = tmp_path / "custom"
    monkeypatch.setenv("APP_HOME", str(target))
    resolved = ha.resolve_app_home()
    assert resolved == target.resolve()


def test_resolve_app_home_treats_empty_as_unset(monkeypatch):
    monkeypatch.setenv("APP_HOME", "")
    assert ha.resolve_app_home() == ha.default_app_home()


def test_resolve_app_home_explicit_env_argument():
    out = ha.resolve_app_home(env={"APP_HOME": str(Path("/tmp/custom"))})
    assert out == Path("/tmp/custom").resolve()


# ----- classify_mode ------------------------------------------------------


@pytest.mark.parametrize("mode", ["link", "copy"])
def test_classify_mode_passthrough(mode):
    assert ha.classify_mode(mode) == mode


def test_classify_mode_auto_posix():
    assert ha.classify_mode("auto", posix=True) == "link"


def test_classify_mode_auto_windows():
    assert ha.classify_mode("auto", posix=False) == "copy"


def test_classify_mode_rejects_unknown():
    with pytest.raises(ValueError):
        ha.classify_mode("bogus")


# ----- write/read install record -----------------------------------------


def _sample_record(tmp_path: Path) -> ha.InstallRecord:
    return ha.write_install_record(
        tmp_path / "home",
        source=tmp_path / "src",
        mode="copy",
        version="1.2.3",
        ci=True,
        bin_dir=tmp_path / "home" / "bin",
    )


def test_write_install_record_creates_file(tmp_path):
    rec = _sample_record(tmp_path)
    target = tmp_path / "home" / "config" / "install.json"
    assert target.is_file()
    payload = json.loads(target.read_text())
    assert payload["version"] == "1.2.3"
    assert payload["mode"] == "copy"
    assert payload["ci"] is True
    assert rec.app_home == str(tmp_path / "home")


def test_write_install_record_atomic_replace(tmp_path):
    _sample_record(tmp_path)
    # Re-write with new fields; final file must reflect new values, not be partial.
    ha.write_install_record(
        tmp_path / "home",
        source=tmp_path / "src2",
        mode="link",
        version="9.9.9",
        ci=False,
    )
    rec = ha.read_install_record(tmp_path / "home")
    assert rec is not None
    assert rec.version == "9.9.9"
    assert rec.mode == "link"
    assert rec.ci is False


def test_read_install_record_missing_returns_none(tmp_path):
    assert ha.read_install_record(tmp_path / "nope") is None


def test_read_install_record_corrupt_returns_none(tmp_path):
    target = tmp_path / "home" / "config" / "install.json"
    target.parent.mkdir(parents=True)
    target.write_text("not json {")
    assert ha.read_install_record(tmp_path / "home") is None


def test_install_record_round_trip(tmp_path):
    rec = _sample_record(tmp_path)
    again = ha.read_install_record(tmp_path / "home")
    assert again is not None
    assert again.to_dict() == rec.to_dict()


def test_install_record_no_temp_files_left(tmp_path):
    _sample_record(tmp_path)
    config_dir = tmp_path / "home" / "config"
    leftovers = [p for p in config_dir.iterdir() if p.name.startswith(".install-")]
    assert leftovers == []


# ----- main CLI shim ------------------------------------------------------


def test_main_resolve(monkeypatch, capsys):
    monkeypatch.delenv("APP_HOME", raising=False)
    rc = ha.main(["resolve"])
    assert rc == 0
    assert ".packetforge" in capsys.readouterr().out


def test_main_mode_link(capsys):
    assert ha.main(["mode", "link"]) == 0
    assert capsys.readouterr().out.strip() == "link"


def test_main_mode_unknown_returns_error():
    with pytest.raises(ValueError):
        ha.main(["mode", "bogus"])


def test_main_record_and_show(tmp_path, capsys):
    rc = ha.main([
        "record",
        str(tmp_path / "home"),
        str(tmp_path / "src"),
        "copy",
        "1.0.0",
        "1",
        str(tmp_path / "home" / "bin"),
    ])
    assert rc == 0
    out = capsys.readouterr().out
    assert '"mode": "copy"' in out

    rc = ha.main(["show", str(tmp_path / "home")])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["version"] == "1.0.0"


def test_main_show_missing_returns_one(tmp_path):
    assert ha.main(["show", str(tmp_path / "nope")]) == 1


def test_main_unknown_command():
    assert ha.main(["bogus"]) == 2


# ----- POSIX-only behavior ------------------------------------------------


@pytest.mark.skipif(os.name != "posix", reason="POSIX-only symlink behavior")
def test_classify_mode_auto_default_on_posix(monkeypatch):
    # When called without the keyword override on a POSIX host we get 'link'.
    assert ha.classify_mode("auto") == "link"
