"""IEC 62443 zone & conduit Mermaid diagram + SL matrix."""

from __future__ import annotations

import json
from pathlib import Path

from ..dem.store import DEMStore
from .markdown import write_artifact


def _safe(s: str) -> str:
    return s.replace("-", "_").replace(":", "_").replace(".", "_")


def build_zone_conduit_diagram(dem: DEMStore) -> str:
    lines = ["```mermaid", "flowchart LR"]
    for z in dem.by_kind("NetworkZone"):
        label = (
            f"{z.id}<br/>{getattr(z, 'purdue_level').value}<br/>"
            f"{getattr(z, 'security_level').value}"
        )
        lines.append(f'  subgraph z_{_safe(z.id)}["{label}"]')
        lines.append(f"    n_{_safe(z.id)}((zone))")
        lines.append("  end")
    for bc in dem.by_kind("NetworkBoundaryControl"):
        lines.append(
            f"  z_{_safe(bc.from_zone)} -- {getattr(bc, 'control_type').value}: {bc.id} --> "
            f"z_{_safe(bc.to_zone)}"
        )
    lines.append("```")
    return "\n".join(lines)


def build_sl_matrix(dem: DEMStore) -> str:
    """Render the SL-T matrix (Target SL per zone vs FR1..FR7)."""
    lines = ["| Zone | Purdue | SL-T | FR1 | FR2 | FR3 | FR4 | FR5 | FR6 | FR7 |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for z in dem.by_kind("NetworkZone"):
        slt = getattr(z, "security_level").value
        lines.append(
            f"| `{z.id}` | {getattr(z, 'purdue_level').value} | {slt} | "
            f"{slt} | {slt} | {slt} | {slt} | {slt} | {slt} | {slt} |"
        )
    if not dem.by_kind("NetworkZone"):
        lines.append("| _(no zones)_ | | | | | | | | | |")
    return "\n".join(lines)


def generate_zone_conduit(dem: DEMStore, out_dir: Path) -> tuple[Path, Path]:
    md = (
        "# Zone & conduit architecture\n\n"
        + build_zone_conduit_diagram(dem)
        + "\n\n## SL-T matrix\n\n"
        + build_sl_matrix(dem)
        + "\n"
    )
    md_path = write_artifact(out_dir, "zone_conduit.md", md)
    payload = {
        "zones": [
            {
                "id": z.id,
                "purdue": getattr(z, "purdue_level").value,
                "sl_t": getattr(z, "security_level").value,
                "type": getattr(z, "zone_type").value,
            }
            for z in dem.by_kind("NetworkZone")
        ],
        "conduits": [
            {
                "id": bc.id,
                "from": bc.from_zone,
                "to": bc.to_zone,
                "control": getattr(bc, "control_type").value,
            }
            for bc in dem.by_kind("NetworkBoundaryControl")
        ],
    }
    json_path = write_artifact(out_dir, "zone_conduit.json", json.dumps(payload, indent=2) + "\n")
    return md_path, json_path


__all__ = [
    "build_zone_conduit_diagram",
    "build_sl_matrix",
    "generate_zone_conduit",
]
