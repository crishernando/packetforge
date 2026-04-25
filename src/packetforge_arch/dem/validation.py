"""DEM validation: Pydantic + cross-element invariants + optional SHACL."""

from __future__ import annotations

from dataclasses import dataclass, field

from .models import (
    AcceptanceCriteria,
    DEMElement,
    Interface,
    Requirement,
    SafetyFunction,
    TestCase,
    VerificationEvent,
)
from .store import DEMStore


@dataclass
class ValidationIssue:
    severity: str  # "error" | "warning" | "info"
    element_id: str
    message: str
    rule_id: str = ""

    def to_dict(self) -> dict[str, str]:
        return {
            "severity": self.severity,
            "element_id": self.element_id,
            "message": self.message,
            "rule_id": self.rule_id,
        }


@dataclass
class ValidationReport:
    issues: list[ValidationIssue] = field(default_factory=list)

    @property
    def errors(self) -> list[ValidationIssue]:
        return [i for i in self.issues if i.severity == "error"]

    @property
    def warnings(self) -> list[ValidationIssue]:
        return [i for i in self.issues if i.severity == "warning"]

    @property
    def is_valid(self) -> bool:
        return not self.errors

    def add(self, issue: ValidationIssue) -> None:
        self.issues.append(issue)

    def to_dict(self) -> dict[str, object]:
        return {
            "is_valid": self.is_valid,
            "error_count": len(self.errors),
            "warning_count": len(self.warnings),
            "issues": [i.to_dict() for i in self.issues],
        }


# ---------------------------------------------------------------------------
# Cross-element invariant checks
# ---------------------------------------------------------------------------


def _check_traces_resolve(store: DEMStore, report: ValidationReport) -> None:
    ids = {e.id for e in store.all()}
    for e in store.all():
        for ref in e.traces_to:
            if ref not in ids:
                report.add(
                    ValidationIssue(
                        severity="error",
                        element_id=e.id,
                        message=f"traces_to references unknown element {ref!r}",
                        rule_id="DEM-TRACE-001",
                    )
                )


def _check_interface_endpoints(store: DEMStore, report: ValidationReport) -> None:
    ids = {e.id for e in store.all()}
    for iface in store.by_kind("Interface"):
        assert isinstance(iface, Interface)
        for end in (iface.source_id, iface.target_id):
            if end not in ids:
                report.add(
                    ValidationIssue(
                        severity="error",
                        element_id=iface.id,
                        message=f"interface endpoint {end!r} not in DEM",
                        rule_id="DEM-IFACE-001",
                    )
                )


def _check_requirements_have_verification(store: DEMStore, report: ValidationReport) -> None:
    test_targets: set[str] = set()
    for tc in store.by_kind("TestCase"):
        assert isinstance(tc, TestCase)
        test_targets.update(tc.requirement_ids)
    for req in store.by_kind("Requirement"):
        assert isinstance(req, Requirement)
        if req.verifiable and req.id not in test_targets:
            report.add(
                ValidationIssue(
                    severity="warning",
                    element_id=req.id,
                    message="verifiable requirement is not covered by any TestCase",
                    rule_id="DEM-REQ-COVER-001",
                )
            )


def _check_safety_function_levels(store: DEMStore, report: ValidationReport) -> None:
    ladder = ["NONE", "SIL1", "SIL2", "SIL3", "SIL4"]
    pl_ladder = ["NONE", "a", "b", "c", "d", "e"]
    for sf in store.by_kind("SafetyFunction"):
        assert isinstance(sf, SafetyFunction)
        if ladder.index(sf.achieved_sil.value) < ladder.index(sf.required_sil.value):
            report.add(
                ValidationIssue(
                    severity="error",
                    element_id=sf.id,
                    message=(
                        f"achieved_sil {sf.achieved_sil.value} below required_sil "
                        f"{sf.required_sil.value}"
                    ),
                    rule_id="DEM-SAFETY-SIL-001",
                )
            )
        if pl_ladder.index(sf.achieved_pl.value) < pl_ladder.index(sf.required_pl.value):
            report.add(
                ValidationIssue(
                    severity="error",
                    element_id=sf.id,
                    message=(
                        f"achieved_pl {sf.achieved_pl.value} below required_pl "
                        f"{sf.required_pl.value}"
                    ),
                    rule_id="DEM-SAFETY-PL-001",
                )
            )


def _check_acceptance_milestone_unique(store: DEMStore, report: ValidationReport) -> None:
    seen: dict[str, str] = {}
    for ac in store.by_kind("AcceptanceCriteria"):
        assert isinstance(ac, AcceptanceCriteria)
        m = ac.milestone.value
        if m in seen:
            report.add(
                ValidationIssue(
                    severity="warning",
                    element_id=ac.id,
                    message=f"second AcceptanceCriteria for {m!r} (also {seen[m]!r})",
                    rule_id="DEM-AC-UNIQUE-001",
                )
            )
        else:
            seen[m] = ac.id


def _check_verification_events_reference_test_cases(
    store: DEMStore, report: ValidationReport
) -> None:
    case_ids = {tc.id for tc in store.by_kind("TestCase")}
    for ve in store.by_kind("VerificationEvent"):
        assert isinstance(ve, VerificationEvent)
        if ve.test_case_id not in case_ids:
            report.add(
                ValidationIssue(
                    severity="error",
                    element_id=ve.id,
                    message=f"VerificationEvent references unknown TestCase {ve.test_case_id!r}",
                    rule_id="DEM-VEVENT-001",
                )
            )


CHECKS = [
    _check_traces_resolve,
    _check_interface_endpoints,
    _check_requirements_have_verification,
    _check_safety_function_levels,
    _check_acceptance_milestone_unique,
    _check_verification_events_reference_test_cases,
]


def validate_dem(store: DEMStore) -> ValidationReport:
    """Run Pydantic + invariants. SHACL is run via ``shacl/runner.py`` separately."""
    report = ValidationReport()
    # Pydantic validation already happened on parse. Re-validate to catch mutations.
    for e in store.all():
        try:
            type(e).model_validate(e.model_dump(mode="json"))
        except Exception as exc:  # pragma: no cover - defensive
            report.add(
                ValidationIssue(
                    severity="error",
                    element_id=e.id,
                    message=f"Pydantic re-validation failed: {exc}",
                    rule_id="DEM-PYDANTIC-001",
                )
            )
    for check in CHECKS:
        check(store, report)
    return report


__all__ = [
    "DEMElement",
    "ValidationIssue",
    "ValidationReport",
    "validate_dem",
]
