#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/_common.sh"
ci_banner "ci:validate-yaml"

"${PACKETFORGE_PY}" - <<'PY'
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__import__("os").environ["PACKETFORGE_REPO_ROOT"])

YAML_FILES = [
    ROOT / ".gitlab-ci.yml",
    ROOT / ".github/workflows/ci.yml",
    ROOT / "docker-compose.yml",
    ROOT / "mkdocs.yml",
    ROOT / "specs/openapi/gateway.yaml",
    ROOT / "specs/spectral.yaml",
    ROOT / ".pre-commit-config.yaml",
]

failures = []
# MkDocs YAML uses Python-tagged callables (e.g. !!python/name:...) which
# safe_load rejects. We delegate to mkdocs' own loader if present; otherwise
# fall back to a permissive loader that ignores unknown tags.
def _load_mkdocs(path: Path) -> None:
    try:
        from mkdocs.utils.yaml import yaml_load  # type: ignore
        with open(path, "r", encoding="utf-8") as fh:
            yaml_load(fh)
        return
    except Exception:  # noqa: BLE001
        pass
    class _Loader(yaml.SafeLoader):
        pass
    def _ignore(loader, tag_suffix, node):  # pragma: no cover
        return None
    _Loader.add_multi_constructor("tag:yaml.org,2002:python/name:", _ignore)
    _Loader.add_multi_constructor("!!python/name:", _ignore)
    with open(path, "r", encoding="utf-8") as fh:
        yaml.load(fh, Loader=_Loader)

for path in YAML_FILES:
    if not path.exists():
        print(f"[skip] {path.relative_to(ROOT)} (not present)")
        continue
    try:
        if path.name == "mkdocs.yml":
            _load_mkdocs(path)
        else:
            with open(path, "r", encoding="utf-8") as fh:
                yaml.safe_load(fh)
        print(f"[ok]   {path.relative_to(ROOT)}")
    except yaml.YAMLError as e:
        print(f"[fail] {path.relative_to(ROOT)}: {e}")
        failures.append(path)

# JSON-with-comments files (VS Code)
def _strip_jsonc(text: str) -> str:
    import re
    text = re.sub(r"^\s*//.*$", "", text, flags=re.MULTILINE)
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
    # remove trailing commas
    text = re.sub(r",(\s*[}\]])", r"\1", text)
    return text

JSONC_FILES = [
    ROOT / ".vscode/tasks.json",
    ROOT / ".vscode/launch.json",
    ROOT / ".vscode/settings.json",
    ROOT / ".vscode/extensions.json",
]
for path in JSONC_FILES:
    if not path.exists():
        print(f"[skip] {path.relative_to(ROOT)} (not present)")
        continue
    try:
        text = path.read_text(encoding="utf-8")
        json.loads(_strip_jsonc(text))
        print(f"[ok]   {path.relative_to(ROOT)} (jsonc)")
    except json.JSONDecodeError as e:
        print(f"[fail] {path.relative_to(ROOT)}: {e}")
        failures.append(path)

# Plain JSON
JSON_FILES = [
    ROOT / "package.json",
    ROOT / "examples/05_opencode_config.json",
]
for path in JSON_FILES:
    if not path.exists():
        print(f"[skip] {path.relative_to(ROOT)} (not present)")
        continue
    try:
        json.loads(path.read_text(encoding="utf-8"))
        print(f"[ok]   {path.relative_to(ROOT)}")
    except json.JSONDecodeError as e:
        print(f"[fail] {path.relative_to(ROOT)}: {e}")
        failures.append(path)

if failures:
    print(f"\n{len(failures)} file(s) failed to parse")
    sys.exit(2)
print("\nall config files parse cleanly")
PY
ci_done "ci:validate-yaml"
