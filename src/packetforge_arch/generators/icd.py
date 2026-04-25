"""Interface Control Document (ICD) generator — one ICD per Interface."""

from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from ..dem.store import DEMStore
from .markdown import write_artifact

TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "templates"


def generate_icds(dem: DEMStore, out_dir: Path) -> list[Path]:
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATE_DIR)),
        autoescape=False,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    template = env.get_template("icd.md.j2")
    icds_by_iface: dict[str, list[str]] = {}
    for icd in dem.by_kind("InterfaceControlDocument"):
        icds_by_iface.setdefault(icd.interface_id, []).append(icd.id)
    written: list[Path] = []
    for iface in dem.by_kind("Interface"):
        body = template.render(
            interface=iface,
            icd_ids=icds_by_iface.get(iface.id, []),
        )
        written.append(write_artifact(out_dir, f"icd-{iface.id}.md", body))
    return written


__all__ = ["generate_icds"]
