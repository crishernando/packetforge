"""NetworkX-backed traceability graph for the DEM.

Nodes are element IDs; edges are ``traces_to`` references. The graph also
supports walks, depth-limited subgraphs, and Mermaid serialisation.
"""

from __future__ import annotations

from collections.abc import Iterable

import networkx as nx

from .models import DEMElement
from .store import DEMStore


class TraceGraph:
    def __init__(self) -> None:
        self.graph: nx.DiGraph = nx.DiGraph()

    @classmethod
    def from_store(cls, store: DEMStore) -> "TraceGraph":
        tg = cls()
        for e in store.all():
            tg.graph.add_node(e.id, kind=e.kind, version=e.version, description=e.description)
        for e in store.all():
            for ref in e.traces_to:
                tg.graph.add_edge(e.id, ref)
            # Add structural edges based on element-specific cross-refs.
            for attr in ("source_id", "target_id", "stakeholder_id", "interface_id",
                         "function_id", "allocated_to", "test_case_id", "procedure_id",
                         "requirement_id", "verification_event_id", "hazard_id",
                         "from_zone", "to_zone", "parent_id"):
                value = getattr(e, attr, None)
                if isinstance(value, str) and value:
                    tg.graph.add_edge(e.id, value, relation=attr)
            for attr in ("requirement_ids", "children_ids", "gate_requirements"):
                value = getattr(e, attr, None)
                if isinstance(value, list):
                    for v in value:
                        if isinstance(v, str) and v:
                            tg.graph.add_edge(e.id, v, relation=attr)
        return tg

    def neighbors_of(self, element_id: str) -> list[str]:
        if element_id not in self.graph:
            return []
        return list(self.graph.successors(element_id))

    def reverse_neighbors_of(self, element_id: str) -> list[str]:
        if element_id not in self.graph:
            return []
        return list(self.graph.predecessors(element_id))

    def walk(self, start: str, depth: int = 2) -> set[str]:
        if start not in self.graph:
            return set()
        nodes: set[str] = {start}
        frontier: set[str] = {start}
        for _ in range(depth):
            nxt: set[str] = set()
            for node in frontier:
                nxt.update(self.graph.successors(node))
                nxt.update(self.graph.predecessors(node))
            nxt -= nodes
            nodes |= nxt
            frontier = nxt
            if not frontier:
                break
        return nodes

    def to_mermaid(self, nodes: Iterable[str] | None = None, *, top_label: str = "DEM") -> str:
        node_set = set(nodes) if nodes is not None else set(self.graph.nodes)
        out = ["```mermaid", "graph LR", f"  classDef dem fill:#eef;", f"  %% {top_label}"]
        for n in sorted(node_set):
            data = self.graph.nodes.get(n, {})
            kind = data.get("kind", "?")
            out.append(f'  {self._safe(n)}["{n}<br/><i>{kind}</i>"]:::dem')
        for u, v in self.graph.edges:
            if u in node_set and v in node_set:
                out.append(f"  {self._safe(u)} --> {self._safe(v)}")
        out.append("```")
        return "\n".join(out)

    @staticmethod
    def _safe(node_id: str) -> str:
        return node_id.replace("-", "_").replace(":", "_").replace(".", "_")

    # --- coverage roll-ups -------------------------------------------------

    def requirements_with_verification(self, store: DEMStore) -> dict[str, bool]:
        out: dict[str, bool] = {}
        case_targets: dict[str, list[str]] = {}
        for tc in store.by_kind("TestCase"):
            case_targets[tc.id] = getattr(tc, "requirement_ids", [])
        verified: set[str] = set()
        for ev in store.by_kind("VerificationEvent"):
            tc_id = getattr(ev, "test_case_id", None)
            if tc_id and getattr(ev, "verdict", None) is not None:
                verified.update(case_targets.get(tc_id, []))
        for req in store.by_kind("Requirement"):
            out[req.id] = req.id in verified
        return out


def trace_subgraph_mermaid(store: DEMStore, start: str, depth: int = 2) -> str:
    tg = TraceGraph.from_store(store)
    nodes = tg.walk(start, depth=depth)
    if not nodes:
        return f"```\n(no element {start!r} in DEM)\n```"
    return tg.to_mermaid(nodes, top_label=f"trace from {start} (depth={depth})")


__all__ = ["TraceGraph", "trace_subgraph_mermaid", "DEMElement"]
