"""Click subcommand group ``packetforge arch ...``.

Wired into the main ``packetforge`` CLI in ``packetforge.cli`` via a small
import-and-attach shim. Importing this module is cheap and side-effect-free.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import click
import yaml

from .changes.ci_integration import emit_github_annotations
from .changes.impact import ChangeRecord, classify_changes, load_zone_rules
from .changes.propagation import propagate
from .dem.enums import ChangeKind
from .dem.store import DEMStore
from .dem.traceability import trace_subgraph_mermaid
from .dem.validation import validate_dem
from .gates.reports import gate_report_json, gate_report_md
from .gates.runner import run_gate
from .generators.aas import generate_aas_submodels
from .generators.add import generate_add
from .generators.hazard_log import generate_hazard_log
from .generators.icd import generate_icds
from .generators.n_squared import generate_n_squared
from .generators.rtm import generate_rtm
from .generators.signal_list import generate_signal_list
from .generators.srs import generate_srs
from .generators.statecharts import generate_statecharts
from .generators.zone_conduit import generate_zone_conduit
from .standards.compliance import build_compliance_map
from .viewpoints import VIEWPOINTS, get_viewpoint


# ---------------------------------------------------------------------------
# Group root
# ---------------------------------------------------------------------------


@click.group(name="arch", help="Architecture description extension (ISO/IEC/IEEE 42010:2022).")
def arch() -> None:
    pass


def _open_store(dem: str | None) -> DEMStore:
    root = Path(dem or "arch/dem")
    store = DEMStore(root)
    store.load()
    return store


# ---------------------------------------------------------------------------
# init
# ---------------------------------------------------------------------------


@arch.command("init")
@click.option("--dem", default="arch/dem", help="DEM directory root (default: arch/dem)")
def init(dem: str) -> None:
    """Scaffold a new DEM directory."""
    store = DEMStore(dem)
    created = store.init_layout()
    click.echo(f"initialised DEM at {dem} ({len(created)} files created)")


# ---------------------------------------------------------------------------
# add element
# ---------------------------------------------------------------------------


@arch.group("add")
def add_group() -> None:
    """Add elements to the DEM."""


@add_group.command("element")
@click.option("--type", "element_type", required=True, help="Element kind (e.g. Requirement)")
@click.option("--id", "element_id", required=True, help="Element id")
@click.option("--from-template", "template", default=None)
@click.option("--dem", default="arch/dem")
def add_element(element_type: str, element_id: str, template: str | None, dem: str) -> None:
    from .dem.models import ELEMENT_TYPES

    if element_type not in ELEMENT_TYPES:
        click.echo(
            f"unknown type {element_type!r}; known: {sorted(ELEMENT_TYPES)}", err=True
        )
        sys.exit(2)
    cls = ELEMENT_TYPES[element_type]
    payload: dict = {"kind": element_type, "id": element_id, "description": ""}
    if element_type == "Interface":
        payload.update({"source_id": "TBD", "target_id": "TBD"})
    if element_type == "RiskControl":
        payload.update({"hazard_id": "TBD"})
    if element_type == "VerificationEvent":
        payload.update({"test_case_id": "TBD"})
    if element_type == "ExecutionTrace":
        payload.update({"requirement_id": "TBD", "test_case_id": "TBD"})
    if element_type == "FunctionAllocation":
        payload.update({"function_id": "TBD", "allocated_to": "TBD"})
    if element_type == "InterfaceControlDocument":
        payload.update({"interface_id": "TBD"})
    if element_type == "NetworkBoundaryControl":
        payload.update({"from_zone": "TBD", "to_zone": "TBD"})
    if element_type == "StakeholderConcern":
        payload.update({"stakeholder_id": "TBD"})
    obj = cls.model_validate(payload)
    store = DEMStore(dem)
    target = store.write(obj)
    click.echo(f"created {target}")


# ---------------------------------------------------------------------------
# validate / validate gate
# ---------------------------------------------------------------------------


@arch.group("validate", invoke_without_command=True)
@click.option("--dem", default="arch/dem")
@click.pass_context
def validate(ctx: click.Context, dem: str) -> None:
    """Validate the DEM (Pydantic + invariants + SHACL shapes)."""
    if ctx.invoked_subcommand is not None:
        ctx.obj = {"dem": dem}
        return
    store = _open_store(dem)
    report = validate_dem(store)
    click.echo(json.dumps(report.to_dict(), indent=2))
    if not report.is_valid:
        sys.exit(1)


@validate.command("gate")
@click.argument("gate_id")
@click.option("--dem", default="arch/dem")
@click.option("--out", default=None, help="optional output directory for reports")
@click.option("--format", "fmt", type=click.Choice(["md", "json", "both"]), default="both")
def validate_gate(gate_id: str, dem: str, out: str | None, fmt: str) -> None:
    store = _open_store(dem)
    result = run_gate(gate_id, store)
    md = gate_report_md(result)
    js = gate_report_json(result)
    if out:
        out_dir = Path(out)
        out_dir.mkdir(parents=True, exist_ok=True)
        if fmt in ("md", "both"):
            (out_dir / f"gate-{gate_id}.md").write_text(md, encoding="utf-8")
        if fmt in ("json", "both"):
            (out_dir / f"gate-{gate_id}.json").write_text(js, encoding="utf-8")
    click.echo(md)
    if not result.passed:
        sys.exit(1)


# ---------------------------------------------------------------------------
# generate
# ---------------------------------------------------------------------------


_GENERATORS = {
    "add": ("ADD.md", lambda store, out_dir, phase: generate_add(store, out_dir, phase=phase)),
    "srs": ("srs.md", lambda store, out_dir, phase: generate_srs(store, out_dir)),
    "icd": ("icd-*.md", lambda store, out_dir, phase: generate_icds(store, out_dir)),
    "n_squared": ("n_squared.md", lambda store, out_dir, phase: generate_n_squared(store, out_dir)),
    "rtm": ("rtm.md", lambda store, out_dir, phase: generate_rtm(store, out_dir)),
    "signal_list": ("signal_list.md", lambda store, out_dir, phase: generate_signal_list(store, out_dir)),
    "aas": ("aas-*.json", lambda store, out_dir, phase: generate_aas_submodels(store, out_dir)),
    "hazard_log": ("hazard_log.md", lambda store, out_dir, phase: generate_hazard_log(store, out_dir)),
    "zone_conduit": ("zone_conduit.md", lambda store, out_dir, phase: generate_zone_conduit(store, out_dir)),
    "statecharts": ("statechart-*.md", lambda store, out_dir, phase: generate_statecharts(store, out_dir)),
}


@arch.command("generate")
@click.argument("artifact")
@click.option("--phase", default=1, type=int)
@click.option("--out", default=None)
@click.option("--dem", default="arch/dem")
def generate(artifact: str, phase: int, out: str | None, dem: str) -> None:
    """Generate one artifact, or pass ``all`` for everything."""
    store = _open_store(dem)
    out_dir = Path(out or f"out/arch/{phase}")
    out_dir.mkdir(parents=True, exist_ok=True)
    targets: list[str]
    if artifact == "all":
        targets = list(_GENERATORS)
    else:
        if artifact not in _GENERATORS:
            click.echo(f"unknown artifact {artifact!r}; known: {sorted(_GENERATORS)}", err=True)
            sys.exit(2)
        targets = [artifact]
    for t in targets:
        _, fn = _GENERATORS[t]
        result = fn(store, out_dir, phase)
        click.echo(f"generated {t}: {result}")


# ---------------------------------------------------------------------------
# view
# ---------------------------------------------------------------------------


@arch.command("view")
@click.argument("viewpoint_id")
@click.option("--dem", default="arch/dem")
def view(viewpoint_id: str, dem: str) -> None:
    store = _open_store(dem)
    if viewpoint_id == "list":
        for k, cls in VIEWPOINTS.items():
            click.echo(f"- {k}: {cls.TITLE}")
        return
    vp = get_viewpoint(viewpoint_id)
    artifact = vp.render(store)
    click.echo(artifact.markdown)


# ---------------------------------------------------------------------------
# impact
# ---------------------------------------------------------------------------


def _git_diff_files(base: str, head: str, dem_root: Path) -> list[tuple[str, ChangeKind]]:
    try:
        out = subprocess.check_output(
            ["git", "diff", "--name-status", f"{base}..{head}", "--", str(dem_root)],
            text=True,
        )
    except (FileNotFoundError, subprocess.CalledProcessError):
        return []
    files: list[tuple[str, ChangeKind]] = []
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        status, path = parts[0], parts[-1]
        if status.startswith("A"):
            kind = ChangeKind.ADDED
        elif status.startswith("D"):
            kind = ChangeKind.REMOVED
        else:
            kind = ChangeKind.MODIFIED
        if path.endswith(".yaml"):
            files.append((path, kind))
    return files


def _record_for_path(path: str, change_kind: ChangeKind) -> ChangeRecord | None:
    p = Path(path)
    if not p.exists() and change_kind != ChangeKind.REMOVED:
        return None
    if change_kind == ChangeKind.REMOVED:
        # Best-effort: derive id and kind from filename.
        return ChangeRecord(
            element_id=p.stem.upper(),
            element_kind="Unknown",
            change_kind=change_kind,
            rationale="file removed",
        )
    try:
        data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    except Exception:
        return None
    return ChangeRecord(
        element_id=data.get("id", p.stem.upper()),
        element_kind=data.get("kind", "Unknown"),
        change_kind=change_kind,
        rationale=f"yaml change ({change_kind.value})",
    )


@arch.command("impact")
@click.option("--base", default="main")
@click.option("--head", default="HEAD")
@click.option("--dem", default="arch/dem")
@click.option("--rules", default=None, help="optional zone_rules.yaml")
@click.option("--out", default=None)
@click.option("--annotations", is_flag=True, help="emit GitHub Actions annotations")
def impact(
    base: str, head: str, dem: str, rules: str | None, out: str | None, annotations: bool
) -> None:
    dem_path = Path(dem)
    diffs = _git_diff_files(base, head, dem_path)
    raw: list[ChangeRecord] = []
    for path, kind in diffs:
        rec = _record_for_path(path, kind)
        if rec is not None:
            raw.append(rec)
    rules_dict = load_zone_rules(Path(rules) if rules else None)
    report = classify_changes(raw, rules=rules_dict)
    report.base = base
    report.head = head
    md = report.to_markdown()
    js = report.to_json()
    out_dir = Path(out or "out/arch")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"impact-{head.replace('/', '_')}.md").write_text(md, encoding="utf-8")
    (out_dir / f"impact-{head.replace('/', '_')}.json").write_text(js, encoding="utf-8")
    propagation = propagate(report)
    click.echo(md)
    if annotations:
        click.echo(emit_github_annotations(report))
    click.echo(
        json.dumps(
            {
                "regenerate": propagation.regenerate,
                "flag_for_review": propagation.flag_for_review,
                "notify": propagation.notify,
                "eco_required": propagation.eco_required,
            },
            indent=2,
        )
    )


# ---------------------------------------------------------------------------
# trace / coverage / standards-map
# ---------------------------------------------------------------------------


@arch.command("trace")
@click.option("--from", "from_id", required=True)
@click.option("--depth", default=2, type=int)
@click.option("--dem", default="arch/dem")
def trace(from_id: str, depth: int, dem: str) -> None:
    store = _open_store(dem)
    click.echo(trace_subgraph_mermaid(store, from_id, depth=depth))


@arch.command("coverage")
@click.option("--dem", default="arch/dem")
def coverage(dem: str) -> None:
    store = _open_store(dem)
    out: dict = {}
    for vp_id, vp_cls in VIEWPOINTS.items():
        vp = vp_cls()
        out[vp_id] = vp.coverage(store).to_dict()
    click.echo(json.dumps(out, indent=2))


@arch.command("standards-map")
@click.option("--dem", default="arch/dem")
def standards_map(dem: str) -> None:
    store = _open_store(dem)
    cmap = build_compliance_map(store)
    click.echo(cmap.to_markdown())


__all__ = ["arch"]
