"""N² interaction matrix from Interface[] adjacency."""

from __future__ import annotations

from pathlib import Path

from ..dem.store import DEMStore
from .markdown import write_artifact


def build_n_squared(dem: DEMStore) -> str:
    nodes: list[str] = []
    for ls in dem.by_kind("LogicalSubsystem"):
        nodes.append(ls.id)
    for ls in dem.by_kind("PhysicalElement"):
        if ls.id not in nodes:
            nodes.append(ls.id)
    extra: set[str] = set()
    for iface in dem.by_kind("Interface"):
        for end in (iface.source_id, iface.target_id):
            if end not in nodes:
                extra.add(end)
    nodes.extend(sorted(extra))
    if not nodes:
        return "_(no nodes — no Interface or LogicalSubsystem elements)_"

    matrix: dict[tuple[str, str], list[str]] = {}
    for iface in dem.by_kind("Interface"):
        matrix.setdefault((iface.source_id, iface.target_id), []).append(iface.id)

    lines = ["| from \\\\ to | " + " | ".join(nodes) + " |"]
    lines.append("| --- |" + "".join(" --- |" for _ in nodes))
    for src in nodes:
        cells = []
        for tgt in nodes:
            if src == tgt:
                cells.append("·")
            elif (src, tgt) in matrix:
                cells.append(", ".join(f"`{i}`" for i in matrix[(src, tgt)]))
            else:
                cells.append("")
        lines.append(f"| `{src}` | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def generate_n_squared(dem: DEMStore, out_dir: Path) -> Path:
    body = "# N² interaction matrix\n\n" + build_n_squared(dem) + "\n"
    return write_artifact(out_dir, "n_squared.md", body)


__all__ = ["build_n_squared", "generate_n_squared"]
