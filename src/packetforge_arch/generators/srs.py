"""System Requirements Specification (SRS) generator (TEMPLATE_PLUS_DEM)."""

from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from ..dem.store import DEMStore
from .markdown import write_artifact

TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "templates"


def _env() -> Environment:
    return Environment(
        loader=FileSystemLoader(str(TEMPLATE_DIR)),
        autoescape=False,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )


def generate_srs(dem: DEMStore, out_dir: Path) -> Path:
    env = _env()
    template = env.get_template("srs.md.j2")
    reqs = sorted(dem.by_kind("Requirement"), key=lambda r: r.id)
    body = template.render(requirements=reqs, count=len(reqs))
    return write_artifact(out_dir, "srs.md", body)


__all__ = ["generate_srs"]
