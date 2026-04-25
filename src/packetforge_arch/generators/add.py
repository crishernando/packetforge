"""Architecture Definition Document (ADD) generator.

Produces a thin governance document containing only viewpoint declarations
and view links (per ISO 42010 §5.6). Lives in HUMAN_AUTHORED_DEM_TRACED mode:
DEM-traced regions are refreshed; surrounding human prose is preserved.
"""

from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from ..dem.store import DEMStore
from ..viewpoints import VIEWPOINTS
from .markdown import update_fenced_section, write_artifact

TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "templates"


def generate_add(dem: DEMStore, out_dir: Path, *, phase: int = 1) -> Path:
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATE_DIR)),
        autoescape=False,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    template = env.get_template("add.md.j2")
    viewpoints = []
    for vp_id, vp_cls in VIEWPOINTS.items():
        vp = vp_cls()
        viewpoints.append(
            {
                "id": vp.ID,
                "title": vp.TITLE,
                "stakeholders": vp.STAKEHOLDERS,
                "concerns": vp.CONCERNS,
                "model_kinds": vp.MODEL_KINDS,
                "standards": [
                    f"{c.standard_id} {c.clause}" for c in vp.STANDARD_BASIS
                ],
                "elements_used": vp.DEM_ELEMENTS_USED,
                "view_link": f"./views/{vp.ID}.md",
            }
        )

    counts = {kind: 0 for kind in {e.kind for e in dem.all()}}
    for e in dem.all():
        counts[e.kind] = counts.get(e.kind, 0) + 1

    body = template.render(
        phase=phase,
        viewpoints=viewpoints,
        dem_counts=counts,
        total_elements=sum(counts.values()),
    )

    target = out_dir / "ADD.md"
    if target.exists():
        existing = target.read_text(encoding="utf-8")
        merged = update_fenced_section(existing, "viewpoint-index", body)
        return write_artifact(out_dir, "ADD.md", merged)
    initial = (
        "# Architecture Definition Document\n\n"
        "_This document is human-authored at the top, but the viewpoint index below "
        "is regenerated from the DEM. Do not hand-edit between the DEM:BEGIN/END "
        "markers — your changes will be overwritten._\n\n"
        f"<!-- DEM:BEGIN viewpoint-index -->\n{body}\n<!-- DEM:END viewpoint-index -->\n"
    )
    return write_artifact(out_dir, "ADD.md", initial)


__all__ = ["generate_add"]
