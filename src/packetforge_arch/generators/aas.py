"""IEC 63278 Asset Administration Shell (AAS) submodel generator.

One AAS submodel package per ``PhysicalElement``. Uses stable element-IDs of
the form ``urn:packetforge:aas:<element-id>`` so re-generation is idempotent.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..dem.store import DEMStore


def _submodel(element: Any) -> dict[str, Any]:
    rami = getattr(element, "rami4", None)
    return {
        "idShort": f"AAS_{element.id}",
        "id": f"urn:packetforge:aas:{element.id}",
        "kind": "Instance",
        "modelType": "Submodel",
        "submodelElements": [
            {
                "idShort": "Nameplate",
                "modelType": "SubmodelElementCollection",
                "value": [
                    {"idShort": "ManufacturerName", "value": getattr(element, "manufacturer", "")},
                    {"idShort": "ManufacturerProductDesignation", "value": getattr(element, "model", "")},
                    {"idShort": "SerialNumber", "value": getattr(element, "serial", "")},
                ],
            },
            {
                "idShort": "TechnicalData",
                "modelType": "SubmodelElementCollection",
                "value": [
                    {"idShort": "Description", "value": element.description},
                    {"idShort": "Location", "value": getattr(element, "location", "")},
                ],
            },
            {
                "idShort": "RAMI",
                "modelType": "SubmodelElementCollection",
                "value": [
                    {"idShort": "Layer", "value": rami.layer.value if rami else ""},
                    {"idShort": "LifeCycle", "value": rami.life_cycle.value if rami else ""},
                    {"idShort": "Hierarchy", "value": rami.hierarchy.value if rami else ""},
                ],
            },
        ],
    }


def generate_aas_submodels(dem: DEMStore, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for p in dem.by_kind("PhysicalElement"):
        sm = _submodel(p)
        target = out_dir / f"aas-{p.id}.json"
        target.write_text(json.dumps(sm, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        written.append(target)
    return written


__all__ = ["generate_aas_submodels"]
