"""Hazard log + risk control + safety function tables."""

from __future__ import annotations

import json
from pathlib import Path

from ..dem.store import DEMStore
from .markdown import write_artifact


def generate_hazard_log(dem: DEMStore, out_dir: Path) -> tuple[Path, Path]:
    md = ["# Hazard log", "", "## Hazards", "",
          "| ID | Severity | Frequency | Exposure | Avoidance | Initial | Residual |",
          "| --- | --- | --- | --- | --- | --- | --- |"]
    payload: dict[str, list] = {"hazards": [], "risk_controls": [], "safety_functions": []}
    for h in dem.by_kind("Hazard"):
        md.append(
            f"| `{h.id}` | {getattr(h, 'severity')} | {getattr(h, 'frequency')} | "
            f"{getattr(h, 'exposure')} | {getattr(h, 'avoidance')} | "
            f"{getattr(h, 'initial_risk', '')} | {getattr(h, 'residual_risk', '')} |"
        )
        payload["hazards"].append({"id": h.id, "description": h.description})
    md.extend(["", "## Risk controls", "", "| ID | Hazard | Type | Description |",
               "| --- | --- | --- | --- |"])
    for rc in dem.by_kind("RiskControl"):
        md.append(
            f"| `{rc.id}` | `{getattr(rc, 'hazard_id', '')}` | "
            f"{getattr(rc, 'control_type', '')} | {getattr(rc, 'description', '')} |"
        )
        payload["risk_controls"].append({"id": rc.id, "hazard_id": getattr(rc, "hazard_id", "")})
    md.extend(["", "## Safety functions", "",
               "| ID | Required SIL | Achieved SIL | Required PL | Achieved PL |",
               "| --- | --- | --- | --- | --- |"])
    for sf in dem.by_kind("SafetyFunction"):
        md.append(
            f"| `{sf.id}` | {getattr(sf, 'required_sil').value} | "
            f"{getattr(sf, 'achieved_sil').value} | "
            f"{getattr(sf, 'required_pl').value} | "
            f"{getattr(sf, 'achieved_pl').value} |"
        )
        payload["safety_functions"].append(
            {
                "id": sf.id,
                "required_sil": getattr(sf, "required_sil").value,
                "achieved_sil": getattr(sf, "achieved_sil").value,
                "required_pl": getattr(sf, "required_pl").value,
                "achieved_pl": getattr(sf, "achieved_pl").value,
            }
        )
    md_path = write_artifact(out_dir, "hazard_log.md", "\n".join(md) + "\n")
    json_path = write_artifact(out_dir, "hazard_log.json", json.dumps(payload, indent=2) + "\n")
    return md_path, json_path


__all__ = ["generate_hazard_log"]
