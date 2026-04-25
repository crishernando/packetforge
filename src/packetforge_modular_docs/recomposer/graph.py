"""Module/assembly dependency graph."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from packetforge_modular_docs.models import Assembly, Module, Snippet
from packetforge_modular_docs.parser import parse_file
from packetforge_modular_docs.validator import collect_files


@dataclass
class Graph:
    nodes: dict[str, dict] = field(default_factory=dict)  # path -> {type, title}
    edges: list[tuple[str, str]] = field(default_factory=list)  # (assembly, module)

    def to_dict(self) -> dict:
        return {"nodes": self.nodes, "edges": self.edges}


def build_graph(root: Path) -> Graph:
    g = Graph()
    files = collect_files(Path(root))
    parsed: dict[str, Module | Assembly | Snippet] = {}
    for f in files:
        try:
            n = parse_file(f)
        except Exception:  # noqa: BLE001
            continue
        key = str(f.relative_to(root))
        parsed[key] = n
        if isinstance(n, Module):
            g.nodes[key] = {"type": n.type.value, "title": n.title or ""}
        elif isinstance(n, Assembly):
            g.nodes[key] = {"type": "assembly", "title": n.title or ""}
        elif isinstance(n, Snippet):
            g.nodes[key] = {"type": "snippet", "title": ""}
    for key, n in parsed.items():
        if isinstance(n, (Assembly, Module)):
            for inc in n.includes:
                target = (Path(root) / Path(key).parent / inc).resolve()
                try:
                    rel = str(target.relative_to(Path(root).resolve()))
                except ValueError:
                    rel = inc
                if rel in g.nodes:
                    g.edges.append((key, rel))
    return g


def render_dot(g: Graph) -> str:
    out = ["digraph modular {"]
    for n, attrs in g.nodes.items():
        label = (attrs.get("title") or n).replace('"', "'")
        kind = attrs.get("type", "")
        shape = {"assembly": "box3d", "concept": "box", "procedure": "ellipse",
                 "reference": "note", "snippet": "plaintext"}.get(kind, "box")
        out.append(f'  "{n}" [label="{label}", shape={shape}];')
    for a, b in g.edges:
        out.append(f'  "{a}" -> "{b}";')
    out.append("}")
    return "\n".join(out)


def render_mermaid(g: Graph) -> str:
    out = ["graph TD"]
    for n, attrs in g.nodes.items():
        label = (attrs.get("title") or n).replace('"', "'")
        out.append(f'  N{abs(hash(n)) % 100000}["{label}"]')
    for a, b in g.edges:
        out.append(f"  N{abs(hash(a)) % 100000} --> N{abs(hash(b)) % 100000}")
    return "\n".join(out)


def render_json(g: Graph) -> str:
    return json.dumps(g.to_dict(), indent=2)


__all__ = ["Graph", "build_graph", "render_dot", "render_mermaid", "render_json"]
