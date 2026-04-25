"""Shared fixtures for the arch test suite."""

from __future__ import annotations

from pathlib import Path

import pytest

from packetforge_arch.dem.store import DEMStore


REPO_ROOT = Path(__file__).resolve().parents[2]
EXAMPLE_DEM = REPO_ROOT / "examples" / "arch" / "aerocomposite-cell" / "dem"


@pytest.fixture(scope="session")
def example_store() -> DEMStore:
    store = DEMStore(EXAMPLE_DEM)
    store.load()
    return store


@pytest.fixture()
def empty_store(tmp_path: Path) -> DEMStore:
    store = DEMStore(tmp_path / "dem")
    store.init_layout()
    return store
