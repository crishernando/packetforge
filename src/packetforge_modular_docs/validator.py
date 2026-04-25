"""MOD### validation rules for Red Hat-style modular docs.

Each rule is a small pure function returning a list of `Violation`s. The
linter runs them all over a corpus and aggregates results.
"""
from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable

from packetforge_modular_docs.models import (
    Assembly,
    Module,
    ModuleType,
    Snippet,
    is_assembly_file,
    is_module_file,
    is_snippet_file,
    model_basename,
)
from packetforge_modular_docs.parser import parse_file

# ---------------------------------------------------------------------------
# Result types
# ---------------------------------------------------------------------------


@dataclass
class Violation:
    rule: str
    path: Path
    message: str
    line: int | None = None

    def to_dict(self) -> dict:
        return {
            "rule": self.rule,
            "path": str(self.path),
            "message": self.message,
            "line": self.line,
        }


@dataclass
class LintReport:
    violations: list[Violation] = field(default_factory=list)
    files: int = 0

    @property
    def passed(self) -> bool:
        return not self.violations

    def to_dict(self) -> dict:
        return {
            "files": self.files,
            "passed": self.passed,
            "violation_count": len(self.violations),
            "violations": [v.to_dict() for v in self.violations],
        }


# ---------------------------------------------------------------------------
# Heuristics
# ---------------------------------------------------------------------------

GERUND_ALLOWLIST = {
    "Set up", "Tear down", "Quickstart",
}

SENTENCE_CASE_BREAKWORDS = {
    "API", "CLI", "DEM", "OIDC", "mTLS", "OpenCode", "OpenAPI", "OTEL",
    "MkDocs", "AAS", "RAMI", "ISA", "ISO", "IEC", "CI", "CD", "PR", "MR",
    "GitHub", "GitLab", "FastAPI", "Pydantic", "PowerShell", "RHEL", "FAT",
    "SAT", "PDR", "CDR", "JSON", "YAML", "AsciiDoc", "AsciiDoctor", "Markdown",
    "TaskPacket", "TaskPackets", "REST", "HTTP", "HTTPS", "SSE", "SHACL",
    "RDF", "DOT", "Mermaid", "MOD", "v1", "JWT", "v2", "VS", "Portkey",
    "Helicone", "Langfuse", "Dash0", "NoOp", "Noop", "OTLP", "SQLite",
    "WebSocket", "OAuth", "AsciiDoctor", "Asciidoctor", "DITA", "GitOps",
    "OpenShift", "Kubernetes", "Windows", "Linux", "Code", "OS", "OSX",
    "macOS", "VSCode", "Pages",
}

ALLOWED_PROCEDURE_HEADINGS = {
    "Prerequisites",
    "Procedure",
    "Verification", "Results", "Result",
    "Troubleshooting", "Troubleshooting steps", "Troubleshooting step",
    "Next steps", "Next step",
    "Additional resources",
}

ALLOWED_ADMONITIONS = {"NOTE", "IMPORTANT", "WARNING"}
DISALLOWED_ADMONITIONS = {"TIP", "CAUTION"}

GERUND_RE = re.compile(r"^(?:[A-Z][a-z]+ing\b)|^(?:Quickstart\b)|^(?:Set up\b)|^(?:Tear down\b)")

NON_GERUND_LEADING_VERBS = {
    "Create", "Run", "Install", "Configure", "Deploy", "Use", "Start",
    "Stop", "Build", "Add", "Remove", "Delete", "Generate", "Make",
}

# ---------------------------------------------------------------------------
# Rule implementations
# ---------------------------------------------------------------------------


def _has_module_prefix(path: Path) -> bool:
    return is_module_file(path) or is_assembly_file(path) or is_snippet_file(path)


def rule_mod001(node, _ctx) -> list[Violation]:
    """File prefix matches OR `:_mod-docs-content-type:` set."""
    if isinstance(node, (Module, Assembly, Snippet)):
        path = node.path
        attrs = getattr(node, "attributes", {}) or {}
        if _has_module_prefix(path):
            return []
        if attrs.get("_mod-docs-content-type"):
            return []
        return [
            Violation(
                "MOD001",
                path,
                "File lacks a module prefix and `:_mod-docs-content-type:` attribute.",
            )
        ]
    return []


def rule_mod002(node, _ctx) -> list[Violation]:
    """Module starts with [id="<basename>_{context}"]."""
    if not isinstance(node, Module):
        return []
    expected_stem = model_basename(node.path)
    if not node.module_id:
        return [Violation("MOD002", node.path, f'Missing [id="{expected_stem}_{{context}}"].')]
    if not (node.module_id.startswith(expected_stem)):
        return [
            Violation(
                "MOD002",
                node.path,
                f'ID "{node.module_id}" should start with "{expected_stem}".',
            )
        ]
    return []


def rule_mod003(node, _ctx) -> list[Violation]:
    """Exactly one H1."""
    if isinstance(node, Snippet):
        return []
    if not isinstance(node, (Module, Assembly)):
        return []
    h1_count = sum(1 for level, _ in node.headings if level == 1)
    if h1_count == 0:
        return [Violation("MOD003", node.path, "No H1 (= Title) found.")]
    if h1_count > 1:
        return [Violation("MOD003", node.path, f"Found {h1_count} H1 headings; expected 1.")]
    return []


def rule_mod004(node, _ctx) -> list[Violation]:
    """Sentence case: only first word capitalized, except known acronyms."""
    if not isinstance(node, (Module, Assembly)) or not node.title:
        return []
    title = node.title.strip(" .")
    words = re.split(r"\s+", title)
    if not words:
        return []
    bad: list[str] = []
    for i, w in enumerate(words):
        # Strip punctuation
        token = re.sub(r"[\(\)\[\]\.,:;!?]", "", w)
        if not token:
            continue
        if i == 0:
            continue  # first word capitalized: OK
        if token in SENTENCE_CASE_BREAKWORDS:
            continue
        if token.lower() in {t.lower() for t in SENTENCE_CASE_BREAKWORDS}:
            continue
        if token[0].isupper() and token.isalpha() and token == token.capitalize():
            # A capitalized non-allowlisted word inside the title.
            bad.append(token)
    if bad:
        return [
            Violation(
                "MOD004",
                node.path,
                f"Title not sentence case (capitalised words: {', '.join(bad)}).",
            )
        ]
    return []


def rule_mod005(node, _ctx) -> list[Violation]:
    """Procedure titles use a gerund form."""
    if not isinstance(node, Module) or node.type is not ModuleType.PROCEDURE:
        return []
    if not node.title:
        return []
    first = node.title.split()[0] if node.title.split() else ""
    if first.lower().endswith("ing"):
        return []
    if node.title in GERUND_ALLOWLIST or first in {"Quickstart"}:
        return []
    return [
        Violation(
            "MOD005",
            node.path,
            f'Procedure title "{node.title}" should start with a gerund (-ing form).',
        )
    ]


def rule_mod006(node, _ctx) -> list[Violation]:
    """Concept/reference titles must be noun phrases (no leading verb)."""
    if not isinstance(node, Module):
        return []
    if node.type not in (ModuleType.CONCEPT, ModuleType.REFERENCE):
        return []
    if not node.title:
        return []
    first = node.title.split()[0] if node.title.split() else ""
    if first in NON_GERUND_LEADING_VERBS:
        return [
            Violation(
                "MOD006",
                node.path,
                f'{node.type.value} title "{node.title}" leads with a verb; use a noun phrase.',
            )
        ]
    if first.lower().endswith("ing") and first not in {"Continuing", "Engineering"}:
        return [
            Violation(
                "MOD006",
                node.path,
                f'{node.type.value} title "{node.title}" uses a gerund; should be a noun phrase.',
            )
        ]
    return []


def rule_mod007(node, _ctx) -> list[Violation]:
    """Procedure modules: only allowed level-2 section headings."""
    if not isinstance(node, Module) or node.type is not ModuleType.PROCEDURE:
        return []
    out = []
    for level, name in node.headings:
        if level == 1:
            continue
        if level == 2 and name not in ALLOWED_PROCEDURE_HEADINGS:
            out.append(
                Violation(
                    "MOD007",
                    node.path,
                    f'Disallowed procedure heading "{name}". Allowed: {sorted(ALLOWED_PROCEDURE_HEADINGS)}.',
                )
            )
        if level >= 3:
            out.append(
                Violation(
                    "MOD007",
                    node.path,
                    f'Subheading "{name}" not allowed in procedure modules.',
                )
            )
    return out


def rule_mod008(node, _ctx) -> list[Violation]:
    """Procedure has at least one numbered step or a bullet under Procedure."""
    if not isinstance(node, Module) or node.type is not ModuleType.PROCEDURE:
        return []
    raw = node.raw
    # Find content between "== Procedure" and the next "== " heading
    m = re.search(
        r"^==\s+Procedure\s*$\n(.*?)(?=^==\s+|\Z)",
        raw,
        flags=re.MULTILINE | re.DOTALL,
    )
    if not m:
        return [Violation("MOD008", node.path, "Procedure module missing `== Procedure` section.")]
    body = m.group(1)
    # AsciiDoc numbered items: leading `. ` (dot+space). Also accept `1.`.
    if re.search(r"^\s*(?:\d+\.|\.)\s+\S", body, flags=re.MULTILINE):
        return []
    if re.search(r"^\s*[\*\-]\s+\S", body, flags=re.MULTILINE):
        return []  # single-step bullet
    return [Violation("MOD008", node.path, "Procedure section has no numbered/bulleted steps.")]


def rule_mod009(node, _ctx) -> list[Violation]:
    """Prerequisites uses bulleted list with parallel structure."""
    if not isinstance(node, Module) or node.type is not ModuleType.PROCEDURE:
        return []
    raw = node.raw
    m = re.search(
        r"^==\s+Prerequisites\s*$\n(.*?)(?=^==\s+|\Z)",
        raw,
        flags=re.MULTILINE | re.DOTALL,
    )
    if not m:
        return []
    body = m.group(1).strip()
    if not body:
        return []
    items = [ln for ln in body.splitlines() if ln.lstrip().startswith(("*", "-"))]
    if not items:
        return [Violation("MOD009", node.path, "Prerequisites section must use a bulleted list.")]
    # Parallel structure heuristic: first non-empty word of each item should
    # share a part-of-speech bucket. Loose check: all start with capital or
    # all start with a backtick / lowercase.
    # Loose heuristic: each item should be a complete sentence-ish prerequisite.
    # Flag only if items mix imperative leading verbs with declarative phrases
    # (heuristic: count items that *start* with a known imperative verb vs not;
    # if both populations are non-empty, flag).
    imperatives = {"Install", "Configure", "Deploy", "Run", "Set", "Enable",
                   "Provision", "Add", "Create", "Open", "Update", "Upgrade"}
    has_imperative = False
    has_declarative = False
    for it in items:
        text = re.sub(r"^[\*\-]\s+", "", it).strip()
        if not text:
            continue
        first = text.split()[0] if text.split() else ""
        if first in imperatives:
            has_imperative = True
        else:
            has_declarative = True
    if has_imperative and has_declarative:
        return [
            Violation(
                "MOD009",
                node.path,
                "Prerequisites items lack parallel structure (mix imperative + declarative).",
            )
        ]
    return []


def rule_mod010(node, _ctx) -> list[Violation]:
    """No module nesting."""
    if not isinstance(node, Module):
        return []
    out = []
    for inc in node.includes:
        base = Path(inc).name.lower()
        if base.startswith(("con-", "con_", "proc-", "proc_", "ref-", "ref_")):
            out.append(
                Violation(
                    "MOD010",
                    node.path,
                    f"Module includes another module ({inc}); modules must not nest.",
                )
            )
    return out


def rule_mod011(node, _ctx) -> list[Violation]:
    """Snippets must NOT have an H1 or [id=...]."""
    if not isinstance(node, Snippet):
        return []
    text = node.raw
    out = []
    if re.search(r"^=\s+\S", text, flags=re.MULTILINE):
        out.append(Violation("MOD011", node.path, "Snippet must not have an H1 (= Title)."))
    if re.search(r'^\[id="', text, flags=re.MULTILINE):
        out.append(Violation("MOD011", node.path, "Snippet must not have [id=...]."))
    return out


def rule_mod012(node, _ctx) -> list[Violation]:
    """Assembly defines :context: BEFORE the first include::."""
    if not isinstance(node, Assembly):
        return []
    text = node.raw
    ctx_pos = -1
    inc_pos = -1
    for m in re.finditer(r"^:context:\s*\S+", text, flags=re.MULTILINE):
        ctx_pos = m.start()
        break
    for m in re.finditer(r"^include::", text, flags=re.MULTILINE):
        inc_pos = m.start()
        break
    if inc_pos == -1:
        return []  # no includes — vacuously fine
    if ctx_pos == -1:
        return [Violation("MOD012", node.path, "Assembly defines no `:context:` attribute.")]
    if ctx_pos > inc_pos:
        return [Violation("MOD012", node.path, "`:context:` must precede first include::.")]
    return []


def rule_mod013(node, _ctx) -> list[Violation]:
    """Use xref:anchor[] not <<anchor>>."""
    raw = getattr(node, "raw", "")
    if not raw:
        return []
    if re.search(r"<<[A-Za-z0-9_\-]+(,[^>]+)?>>", raw):
        return [
            Violation(
                "MOD013",
                node.path,
                "Use `xref:anchor[]` form for cross-references, not `<<anchor>>`.",
            )
        ]
    return []


def rule_mod014(node, _ctx) -> list[Violation]:
    """No [discrete] tags."""
    raw = getattr(node, "raw", "")
    if "[discrete]" in raw:
        return [Violation("MOD014", node.path, "`[discrete]` is deprecated; remove it.")]
    return []


def rule_mod015(node, _ctx) -> list[Violation]:
    """No `Limitations` heading."""
    if not isinstance(node, (Module, Assembly)):
        return []
    for _, name in node.headings:
        if name.strip().lower() == "limitations":
            return [
                Violation(
                    "MOD015",
                    node.path,
                    "`Limitations` heading is deprecated; integrate into prose.",
                )
            ]
    return []


def rule_mod016(node, _ctx) -> list[Violation]:
    """Nested assemblies must save/restore :context: with parent-context."""
    if not isinstance(node, Assembly):
        return []
    text = node.raw
    nested = re.search(r"^include::assembly[-_]", text, flags=re.MULTILINE)
    if not nested:
        return []
    if "parent-context" not in text:
        return [
            Violation(
                "MOD016",
                node.path,
                "Nested assembly must save/restore `:context:` via `parent-context`.",
            )
        ]
    return []


def rule_mod017(node, _ctx) -> list[Violation]:
    """Admonitions limited to NOTE/IMPORTANT/WARNING."""
    raw = getattr(node, "raw", "")
    out = []
    for m in re.finditer(r"^(?:\[(NOTE|IMPORTANT|WARNING|TIP|CAUTION)\]|(NOTE|IMPORTANT|WARNING|TIP|CAUTION):)\s",
                         raw, flags=re.MULTILINE):
        kind = (m.group(1) or m.group(2)).upper()
        if kind in DISALLOWED_ADMONITIONS:
            out.append(
                Violation(
                    "MOD017",
                    node.path,
                    f"Admonition `{kind}` not allowed; use NOTE / IMPORTANT / WARNING.",
                )
            )
    return out


def rule_mod018(node, _ctx) -> list[Violation]:
    """Module is standalone-renderable: introductory paragraph after H1 must
    not start with a forward-reference like 'As described above' / 'See above'.
    """
    if not isinstance(node, Module):
        return []
    text = node.raw
    m = re.search(r"^=\s+.+\n+(?:\[.*\]\n)?(?P<intro>(?:[^\n=].*\n?)+)", text, flags=re.MULTILINE)
    if not m:
        return [Violation("MOD018", node.path, "Module has no introductory paragraph after H1.")]
    intro = m.group("intro").strip()
    if not intro:
        return [Violation("MOD018", node.path, "Module introduction is empty.")]
    bad_phrases = ("As described above", "See above", "As mentioned above", "As discussed earlier")
    for bad in bad_phrases:
        if bad.lower() in intro.lower():
            return [
                Violation(
                    "MOD018",
                    node.path,
                    f'Module introduction uses forward reference "{bad}".',
                )
            ]
    return []


def rule_mod019_corpus(corpus: list, _ctx) -> list[Violation]:
    """No duplicate IDs across the corpus."""
    seen: dict[str, list[Path]] = defaultdict(list)
    for n in corpus:
        if isinstance(n, (Module, Assembly)) and n.module_id:
            seen[n.module_id].append(n.path)
    out: list[Violation] = []
    for k, paths in seen.items():
        if len(paths) > 1 and "{context}" not in k:
            for p in paths[1:]:
                out.append(
                    Violation(
                        "MOD019",
                        p,
                        f'Duplicate ID "{k}" — use {{context}} to reuse.',
                    )
                )
    return out


def rule_mod020(node, ctx) -> list[Violation]:
    """Module file lives in correct directory under modules/, assemblies/,
    or snippets/."""
    base = Path(getattr(ctx, "root", Path("."))).resolve()
    p = node.path.resolve()
    try:
        rel = p.relative_to(base)
    except ValueError:
        rel = p
    parts = rel.parts
    if isinstance(node, Module):
        if not any(part == "modules" for part in parts):
            return [Violation("MOD020", node.path, "Module file should live under `modules/`.")]
    if isinstance(node, Assembly):
        if not any(part == "assemblies" for part in parts):
            return [
                Violation(
                    "MOD020",
                    node.path,
                    "Assembly file should live under `assemblies/`.",
                )
            ]
    if isinstance(node, Snippet):
        if not any(part == "snippets" for part in parts):
            return [Violation("MOD020", node.path, "Snippet file should live under `snippets/`.")]
    return []


# ---------------------------------------------------------------------------
# Driver
# ---------------------------------------------------------------------------


@dataclass
class LintContext:
    root: Path


PER_FILE_RULES: list[tuple[str, Callable]] = [
    ("MOD001", rule_mod001),
    ("MOD002", rule_mod002),
    ("MOD003", rule_mod003),
    ("MOD004", rule_mod004),
    ("MOD005", rule_mod005),
    ("MOD006", rule_mod006),
    ("MOD007", rule_mod007),
    ("MOD008", rule_mod008),
    ("MOD009", rule_mod009),
    ("MOD010", rule_mod010),
    ("MOD011", rule_mod011),
    ("MOD012", rule_mod012),
    ("MOD013", rule_mod013),
    ("MOD014", rule_mod014),
    ("MOD015", rule_mod015),
    ("MOD016", rule_mod016),
    ("MOD017", rule_mod017),
    ("MOD018", rule_mod018),
    ("MOD020", rule_mod020),
]

CORPUS_RULES: list[tuple[str, Callable]] = [
    ("MOD019", rule_mod019_corpus),
]


def collect_files(root: Path) -> list[Path]:
    if root.is_file():
        return [root]
    files = sorted(
        p for p in root.rglob("*.adoc")
        if p.is_file() and not p.name.startswith("_")
    )
    return files


def lint_path(root: Path) -> LintReport:
    root = Path(root)
    files = collect_files(root)
    ctx = LintContext(root=root)
    parsed = []
    report = LintReport(files=len(files))
    for f in files:
        try:
            node = parse_file(f)
        except Exception as e:  # noqa: BLE001
            report.violations.append(Violation("PARSE", f, f"parse error: {e}"))
            continue
        parsed.append(node)
        for _rid, rfn in PER_FILE_RULES:
            report.violations.extend(rfn(node, ctx))
    for _rid, rfn in CORPUS_RULES:
        report.violations.extend(rfn(parsed, ctx))
    return report


__all__ = [
    "LintContext",
    "LintReport",
    "Violation",
    "lint_path",
    "collect_files",
    "PER_FILE_RULES",
    "CORPUS_RULES",
]
