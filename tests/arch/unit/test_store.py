"""Tests for DEMStore."""

from __future__ import annotations

from pathlib import Path

import pytest

from packetforge_arch.dem.models import Requirement
from packetforge_arch.dem.store import DEMStore


def test_init_layout_creates_dirs(tmp_path: Path):
    store = DEMStore(tmp_path / "dem")
    files = store.init_layout()
    assert files
    assert (tmp_path / "dem" / "requirement").is_dir()
    assert (tmp_path / "dem" / "README.md").exists()


def test_write_and_load(tmp_path: Path):
    store = DEMStore(tmp_path / "dem")
    r = Requirement(id="REQ-A", statement="The system shall be fast.")
    store.write(r)
    store2 = DEMStore(tmp_path / "dem")
    store2.load()
    assert "REQ-A" in store2
    assert store2.get("REQ-A").statement == "The system shall be fast."


def test_duplicate_id_raises(tmp_path: Path):
    d = tmp_path / "dem" / "requirement"
    d.mkdir(parents=True)
    yaml_text = (
        "kind: Requirement\nid: REQ-DUP\nversion: 0.1.0\nstatement: Hello world.\n"
    )
    (d / "a.yaml").write_text(yaml_text, encoding="utf-8")
    (d / "b.yaml").write_text(yaml_text, encoding="utf-8")
    store = DEMStore(tmp_path / "dem")
    with pytest.raises(ValueError):
        store.load()


def test_by_kind_filter(tmp_path: Path):
    store = DEMStore(tmp_path / "dem")
    store.write(Requirement(id="REQ-1", statement="hello world"))
    store.write(Requirement(id="REQ-2", statement="goodbye world"))
    assert len(store.by_kind("Requirement")) == 2


def test_atomic_write_no_partial_files(tmp_path: Path):
    store = DEMStore(tmp_path / "dem")
    r = Requirement(id="REQ-X", statement="hello world test text")
    store.write(r)
    # Confirm only the .yaml file exists, no .tmp leftovers.
    leftovers = list((tmp_path / "dem" / "requirement").glob(".REQ*.tmp"))
    assert leftovers == []
