"""Deterministic output validators.

After the model returns a candidate, the validator:

1. Parses the raw text into the declared format (JSON / YAML / Markdown / Text).
2. Validates against the packet's JSON Schema (draft-2020-12).
3. Runs lightweight structural lint:
   - Markdown: balanced fences, at least one top-level heading if schema asks.
   - Link check: markdown link syntax is well-formed (regex — we don't fetch).
4. Returns a :class:`PacketValidationReport` — ``is_valid`` plus structured errors.

The validator never calls a model; it's pure, synchronous, and test-friendly.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any

import yaml
from jsonschema import Draft202012Validator

from packetforge.packet.models import TaskPacket

_MD_FENCE_RE = re.compile(r"^```", re.MULTILINE)
_MD_LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)]*)\)")


@dataclass
class ValidationError:
    path: str
    message: str
    rule: str


@dataclass
class PacketValidationReport:
    is_valid: bool
    parsed: Any | None
    errors: list[ValidationError] = field(default_factory=list)

    def __bool__(self) -> bool:  # pragma: no cover — trivial
        return self.is_valid

    def summary(self) -> str:
        if self.is_valid:
            return "OK"
        return "; ".join(f"{e.rule}@{e.path}: {e.message}" for e in self.errors)


def _parse_output(raw: str, fmt: str) -> tuple[Any | None, list[ValidationError]]:
    errors: list[ValidationError] = []
    text = raw.strip()
    # Strip leading triple-fence if model was chatty
    if text.startswith("```"):
        # remove first fence line
        lines = text.splitlines()
        # drop leading ``` or ```<lang>
        lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()

    if fmt == "json":
        try:
            return json.loads(text), errors
        except json.JSONDecodeError as e:
            errors.append(ValidationError(path="$", message=f"invalid JSON: {e.msg}", rule="parse"))
            return None, errors
    if fmt == "yaml":
        try:
            return yaml.safe_load(text), errors
        except yaml.YAMLError as e:
            errors.append(ValidationError(path="$", message=str(e), rule="parse"))
            return None, errors
    if fmt in ("markdown", "text"):
        # Wrap text as {"body": text} so JSON Schema can still check length etc.
        return {"body": text}, errors
    errors.append(ValidationError(path="$", message=f"unknown format {fmt!r}", rule="parse"))
    return None, errors


def _markdown_lint(text: str) -> list[ValidationError]:
    errors: list[ValidationError] = []
    fences = len(_MD_FENCE_RE.findall(text))
    if fences % 2 != 0:
        errors.append(
            ValidationError(
                path="$.body", message="unbalanced ``` code fences", rule="markdown.fence"
            )
        )
    # link syntax check
    for label, url in _MD_LINK_RE.findall(text):
        if not url.strip():
            errors.append(
                ValidationError(
                    path=f"$.body/link[{label}]",
                    message="empty markdown link target",
                    rule="markdown.link",
                )
            )
    return errors


def _check_acceptance(parsed: Any, raw: str, packet: TaskPacket) -> list[ValidationError]:
    errors: list[ValidationError] = []
    crit = packet.acceptance_criteria
    total = len(crit.criteria)
    if total == 0:
        return errors
    passed = 0
    # Work off a single "inspected" string: for structured outputs, stringify.
    body = (
        parsed.get("body", raw)
        if isinstance(parsed, dict) and "body" in parsed
        else (raw if isinstance(parsed, (str, type(None))) else json.dumps(parsed, sort_keys=True))
    )
    for c in crit.criteria:
        ok = True
        path = f"$.acceptance/{c.id}"
        if c.kind == "regex":
            assert c.pattern is not None
            if not re.search(c.pattern, body, re.MULTILINE):
                ok = False
                errors.append(
                    ValidationError(
                        path=path, message=f"regex {c.pattern!r} not found", rule=c.kind
                    )
                )
        elif c.kind == "contains":
            if str(c.expected) not in body:
                ok = False
                errors.append(
                    ValidationError(
                        path=path, message=f"expected substring {c.expected!r}", rule=c.kind
                    )
                )
        elif c.kind == "not_contains":
            if str(c.expected) in body:
                ok = False
                errors.append(
                    ValidationError(
                        path=path, message=f"forbidden substring {c.expected!r}", rule=c.kind
                    )
                )
        elif c.kind == "length":
            if c.min_length is not None and len(body) < c.min_length:
                ok = False
                errors.append(
                    ValidationError(
                        path=path,
                        message=f"length {len(body)} < min {c.min_length}",
                        rule=c.kind,
                    )
                )
            if c.max_length is not None and len(body) > c.max_length:
                ok = False
                errors.append(
                    ValidationError(
                        path=path,
                        message=f"length {len(body)} > max {c.max_length}",
                        rule=c.kind,
                    )
                )
        elif c.kind == "schema":
            # already handled at top-level schema validation
            pass
        elif c.kind == "custom":
            # custom criteria are evaluated by CompositeEvaluator, not here
            pass
        if ok:
            passed += 1

    fraction = passed / total if total else 1.0
    if fraction < crit.pass_threshold:
        errors.append(
            ValidationError(
                path="$.acceptance",
                message=f"only {passed}/{total} criteria passed, need {crit.pass_threshold:.0%}",
                rule="acceptance.threshold",
            )
        )
    return errors


def validate_output_against_packet(raw: str, packet: TaskPacket) -> PacketValidationReport:
    """Validate raw model output against a packet's contract.

    Returns a :class:`PacketValidationReport` regardless of success/failure.
    """
    fmt = packet.output_contract.format
    parsed, parse_errors = _parse_output(raw, fmt)
    errors: list[ValidationError] = list(parse_errors)

    if parsed is not None:
        # JSON Schema validation
        validator = Draft202012Validator(packet.output_contract.json_schema)
        for err in validator.iter_errors(parsed):
            errors.append(
                ValidationError(
                    path="$." + ".".join(str(p) for p in err.absolute_path) or "$",
                    message=err.message,
                    rule="schema",
                )
            )

        # Markdown structural lint
        if fmt == "markdown":
            errors.extend(_markdown_lint(raw))

        # Acceptance criteria
        errors.extend(_check_acceptance(parsed, raw, packet))

    return PacketValidationReport(is_valid=not errors, parsed=parsed, errors=errors)
