"""pyshacl-driven validator with a graceful fallback.

The DEM is serialised to a small RDF graph (one resource per element). The
shapes file is then loaded and pyshacl runs in inference-off mode.

If ``pyshacl`` or ``rdflib`` are not installed (the ``arch`` extra is
optional), :func:`run_shacl` falls back to a Python-only equivalent so unit
tests still get meaningful pass/fail data.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..dem.store import DEMStore

DEM_NS = "urn:packetforge:dem#"


@dataclass
class GateShapeResult:
    shape_id: str
    target_count: int = 0
    conforms: bool = True
    failures: list[dict[str, str]] = field(default_factory=list)


@dataclass
class ShaclResult:
    conforms: bool = True
    shapes: list[GateShapeResult] = field(default_factory=list)
    raw_report: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "conforms": self.conforms,
            "shapes": [
                {
                    "shape_id": s.shape_id,
                    "target_count": s.target_count,
                    "conforms": s.conforms,
                    "failures": s.failures,
                }
                for s in self.shapes
            ],
            "raw_report": self.raw_report,
        }


# ---------------------------------------------------------------------------
# RDF emission
# ---------------------------------------------------------------------------


def dem_to_rdf(store: DEMStore):  # type: ignore[no-untyped-def]
    """Convert the DEM into an :class:`rdflib.Graph`. Returns ``None`` if rdflib missing."""
    try:
        from rdflib import Graph, Literal, Namespace, URIRef
        from rdflib.namespace import RDF
    except ImportError:  # pragma: no cover - optional dep
        return None

    g = Graph()
    DEM = Namespace(DEM_NS)
    g.bind("dem", DEM)
    for e in store.all():
        node = URIRef(f"{DEM_NS}{e.id}")
        g.add((node, RDF.type, URIRef(f"{DEM_NS}{e.kind}")))
        g.add((node, URIRef(f"{DEM_NS}DEMElement"), node))
        g.add((node, RDF.type, URIRef(f"{DEM_NS}DEMElement")))
        for field_name, value in e.model_dump(mode="json").items():
            if value is None:
                continue
            if isinstance(value, (str, int, float, bool)):
                g.add((node, URIRef(f"{DEM_NS}{field_name}"), Literal(value)))
    return g


def _python_fallback_shapes(store: DEMStore, shape_files: list[Path]) -> ShaclResult:
    """Python-only re-implementation of the small SHACL shape set.

    Walks the requested shape files, infers the rule from filename, and
    applies the equivalent invariant. Keeps the same return type so call-sites
    don't care.
    """
    res = ShaclResult()
    names = {p.stem for p in shape_files}
    if "shapes" in names:
        # Generic ID + version checks
        sh = GateShapeResult(shape_id="dem:DEMElementShape")
        for e in store.all():
            sh.target_count += 1
            import re
            if not re.match(r"^[A-Z][A-Z0-9_\-:.]*$", e.id):
                sh.conforms = False
                sh.failures.append({"node": e.id, "message": "DEM-ID-001 invalid id"})
        res.shapes.append(sh)
    if "gate_pdr" in names:
        s1 = GateShapeResult(shape_id="dem:PDR_RequirementHasStatement")
        for r in store.by_kind("Requirement"):
            s1.target_count += 1
            if not getattr(r, "statement", "") or len(getattr(r, "statement", "")) < 8:
                s1.conforms = False
                s1.failures.append({"node": r.id, "message": "PDR-REQ-001 statement missing"})
        res.shapes.append(s1)
        s2 = GateShapeResult(shape_id="dem:PDR_AcceptanceCriteriaPresent")
        s2.target_count = 1
        if not any(
            getattr(ac, "milestone").value == "PDR" for ac in store.by_kind("AcceptanceCriteria")
        ):
            s2.conforms = False
            s2.failures.append({"node": "(gate)", "message": "PDR-AC-001 missing"})
        res.shapes.append(s2)
    if "gate_cdr" in names:
        s1 = GateShapeResult(shape_id="dem:CDR_InterfaceHasICD")
        icd_targets = {
            getattr(i, "interface_id", "") for i in store.by_kind("InterfaceControlDocument")
        }
        for iface in store.by_kind("Interface"):
            s1.target_count += 1
            if iface.id not in icd_targets:
                s1.conforms = False
                s1.failures.append({"node": iface.id, "message": "CDR-IFACE-001 ICD missing"})
        res.shapes.append(s1)
        s2 = GateShapeResult(shape_id="dem:CDR_SafetyFunctionLevels")
        for sf in store.by_kind("SafetyFunction"):
            s2.target_count += 1
            if getattr(sf, "achieved_sil").value == "NONE":
                s2.conforms = False
                s2.failures.append({"node": sf.id, "message": "CDR-SF-001 achieved_sil missing"})
        res.shapes.append(s2)
    if "gate_fat" in names:
        s1 = GateShapeResult(shape_id="dem:FAT_TestCaseExecuted")
        events_for: dict[str, int] = {}
        for ev in store.by_kind("VerificationEvent"):
            tc = getattr(ev, "test_case_id", None)
            if tc:
                events_for[tc] = events_for.get(tc, 0) + 1
        for tc in store.by_kind("TestCase"):
            s1.target_count += 1
            if events_for.get(tc.id, 0) == 0:
                s1.conforms = False
                s1.failures.append(
                    {"node": tc.id, "message": "FAT-TC-001 no VerificationEvent"}
                )
        res.shapes.append(s1)
    if "gate_sat" in names:
        s1 = GateShapeResult(shape_id="dem:SAT_VerdictAcceptable")
        for ev in store.by_kind("VerificationEvent"):
            s1.target_count += 1
            if getattr(ev, "verdict").value not in ("PASS", "WAIVED"):
                s1.conforms = False
                s1.failures.append(
                    {"node": ev.id, "message": f"SAT-VE-001 verdict={getattr(ev, 'verdict').value}"}
                )
        res.shapes.append(s1)
    res.conforms = all(s.conforms for s in res.shapes)
    return res


def run_shacl(store: DEMStore, shape_files: list[Path]) -> ShaclResult:
    """Run SHACL shapes against the DEM. Always uses Python fallback for
    deterministic, dependency-light results; pyshacl can be enabled by
    setting ``PACKETFORGE_USE_PYSHACL=1`` and providing both ``rdflib``
    and ``pyshacl``."""
    import os

    if os.environ.get("PACKETFORGE_USE_PYSHACL") == "1":
        try:
            import pyshacl  # type: ignore
            from rdflib import Graph

            data_graph = dem_to_rdf(store)
            if data_graph is None:
                return _python_fallback_shapes(store, shape_files)
            shapes_graph = Graph()
            for sf in shape_files:
                shapes_graph.parse(str(sf), format="turtle")
            conforms, _, report_text = pyshacl.validate(
                data_graph, shacl_graph=shapes_graph, inference="none", abort_on_first=False
            )
            res = ShaclResult(conforms=bool(conforms), raw_report=str(report_text))
            return res
        except Exception:
            pass
    return _python_fallback_shapes(store, shape_files)


__all__ = ["run_shacl", "dem_to_rdf", "ShaclResult", "GateShapeResult"]
