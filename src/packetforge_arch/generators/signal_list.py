"""Signal list / UNS tag register generator."""

from __future__ import annotations

import json
from pathlib import Path

from ..dem.store import DEMStore
from .markdown import write_artifact


def generate_signal_list(dem: DEMStore, out_dir: Path) -> tuple[Path, Path]:
    md_lines = ["# Signal list / UNS tag register", ""]
    md_lines.append("| Signal | Type | Unit | Range | Deadband | UNS path |")
    md_lines.append("| --- | --- | --- | --- | --- | --- |")
    payload: list[dict] = []
    for s in dem.by_kind("Signal"):
        rng = ""
        if getattr(s, "range_min", None) is not None and getattr(s, "range_max", None) is not None:
            rng = f"{s.range_min}–{s.range_max}"
        md_lines.append(
            f"| `{s.id}` | {getattr(s, 'signal_type').value} | "
            f"{getattr(s, 'engineering_unit', '')} | {rng} | "
            f"{getattr(s, 'deadband', '')} | `{getattr(s, 'uns_path', '')}` |"
        )
        payload.append(
            {
                "id": s.id,
                "type": getattr(s, "signal_type").value,
                "unit": getattr(s, "engineering_unit", ""),
                "range_min": getattr(s, "range_min", None),
                "range_max": getattr(s, "range_max", None),
                "deadband": getattr(s, "deadband", None),
                "uns_path": getattr(s, "uns_path", ""),
            }
        )
    md_path = write_artifact(out_dir, "signal_list.md", "\n".join(md_lines) + "\n")
    json_path = write_artifact(out_dir, "signal_list.json", json.dumps(payload, indent=2) + "\n")
    return md_path, json_path


__all__ = ["generate_signal_list"]
