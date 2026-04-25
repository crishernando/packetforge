"""Estimate context budgets from an actual repo.

Heuristic: count source LOC, infer an average tokens-per-line factor,
project a ceiling and pick a compaction threshold below it. This is
intentionally conservative; the recommender combines it with corpus
runs for the final number.
"""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass
from pathlib import Path

# Empirically ~3.6 tokens per line of typical source code (averaged across
# Python, TypeScript, Go and JSON). Tweak if telemetry says otherwise.
TOKENS_PER_LINE = 3.6
DEFAULT_RESERVE = 4096


@dataclass
class BudgetEstimate:
    files_scanned: int
    lines_scanned: int
    estimated_input_tokens: int
    recommended_max_input: int
    recommended_compaction: int
    reserve_tokens: int = DEFAULT_RESERVE

    def to_dict(self) -> dict[str, int]:
        return dataclasses.asdict(self)


_INCLUDE_SUFFIXES = {
    ".py", ".pyi", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs",
    ".java", ".kt", ".rb", ".cs", ".cpp", ".cc", ".c", ".h",
    ".hpp", ".swift", ".scala", ".php", ".sh", ".ps1",
    ".yaml", ".yml", ".json", ".toml", ".md", ".adoc",
}
_SKIP_DIRS = {".git", ".venv", "node_modules", "dist", "build", ".tox", "__pycache__"}


def _iter_files(root: Path):
    stack = [root]
    while stack:
        d = stack.pop()
        try:
            entries = list(d.iterdir())
        except (OSError, PermissionError):
            continue
        for entry in entries:
            if entry.is_dir():
                if entry.name in _SKIP_DIRS:
                    continue
                stack.append(entry)
            elif entry.is_file() and entry.suffix.lower() in _INCLUDE_SUFFIXES:
                yield entry


def estimate_budget(root: Path, *, ceiling: int = 200_000) -> BudgetEstimate:
    """Estimate a sensible context budget for the given repo root."""

    files = 0
    lines = 0
    for path in _iter_files(root):
        files += 1
        try:
            with path.open("r", encoding="utf-8", errors="ignore") as fh:
                for _ in fh:
                    lines += 1
        except OSError:
            continue

    estimated = int(lines * TOKENS_PER_LINE)
    # Recommend max_input as min(ceiling, max(64k, estimated * 0.25)).
    recommended_max = max(64_000, min(ceiling, int(estimated * 0.25)))
    # Compaction at 75 % of max so there's headroom for the next reply.
    compaction = int(recommended_max * 0.75)
    return BudgetEstimate(
        files_scanned=files,
        lines_scanned=lines,
        estimated_input_tokens=estimated,
        recommended_max_input=recommended_max,
        recommended_compaction=compaction,
    )
