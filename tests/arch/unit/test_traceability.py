"""Tests for the DEM trace graph."""

from __future__ import annotations

from packetforge_arch.dem.models import Requirement, TestCase
from packetforge_arch.dem.store import DEMStore
from packetforge_arch.dem.traceability import TraceGraph, trace_subgraph_mermaid


def test_trace_graph_basic(tmp_path):
    store = DEMStore(tmp_path / "dem")
    store.write(Requirement(id="REQ-1", statement="hello world test", traces_to=["REQ-2"]))
    store.write(Requirement(id="REQ-2", statement="goodbye world test"))
    tg = TraceGraph.from_store(store)
    assert "REQ-1" in tg.graph
    assert "REQ-2" in tg.graph.successors("REQ-1")


def test_trace_walk_depth(tmp_path):
    store = DEMStore(tmp_path / "dem")
    store.write(Requirement(id="REQ-1", statement="hello world", traces_to=["REQ-2"]))
    store.write(Requirement(id="REQ-2", statement="hello world", traces_to=["REQ-3"]))
    store.write(Requirement(id="REQ-3", statement="hello world"))
    tg = TraceGraph.from_store(store)
    assert tg.walk("REQ-1", depth=1) == {"REQ-1", "REQ-2"}
    assert tg.walk("REQ-1", depth=2) == {"REQ-1", "REQ-2", "REQ-3"}


def test_trace_subgraph_mermaid_unknown_returns_message(tmp_path):
    store = DEMStore(tmp_path / "dem")
    out = trace_subgraph_mermaid(store, "GHOST", depth=1)
    assert "GHOST" in out


def test_trace_via_test_case_links(tmp_path):
    store = DEMStore(tmp_path / "dem")
    store.write(Requirement(id="REQ-1", statement="hello world test"))
    store.write(TestCase(id="TC-1", requirement_ids=["REQ-1"], expected_outcome="ok"))
    tg = TraceGraph.from_store(store)
    assert "REQ-1" in tg.graph.successors("TC-1")
