#!/usr/bin/env pwsh
#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
. "$PSScriptRoot/_common.ps1"

Write-CiBanner 'ci:validate-yaml'

# Write the Python validation script to a temp file so we can invoke it
# portably without any bash/heredoc dependency.
$pyScript = Join-Path ([System.IO.Path]::GetTempPath()) 'pf_validate_yaml.py'

$pyCode = @'
import json
import sys
import re
from pathlib import Path

try:
    import yaml
except ImportError:
    print("[skip] PyYAML not installed")
    sys.exit(0)

ROOT = Path(sys.argv[1])

YAML_FILES = [
    ROOT / ".gitlab-ci.yml",
    ROOT / ".github/workflows/ci.yml",
    ROOT / ".github/workflows/issue-to-branch.yml",
    ROOT / ".github/workflows/issue-state-sync.yml",
    ROOT / ".github/workflows/release-pr.yml",
    ROOT / "docker-compose.yml",
    ROOT / "mkdocs.yml",
    ROOT / "specs/openapi/gateway.yaml",
    ROOT / "specs/spectral.yaml",
    ROOT / ".pre-commit-config.yaml",
    ROOT / ".github/labels.yml",
    ROOT / ".github/ISSUE_TEMPLATE/feature.yml",
    ROOT / ".github/ISSUE_TEMPLATE/bug.yml",
    ROOT / ".github/ISSUE_TEMPLATE/chore.yml",
    ROOT / ".github/ISSUE_TEMPLATE/docs.yml",
    ROOT / ".github/ISSUE_TEMPLATE/security.yml",
    ROOT / ".github/ISSUE_TEMPLATE/release.yml",
    ROOT / ".github/ISSUE_TEMPLATE/config.yml",
]

failures = []

def _load_mkdocs(path: Path) -> None:
    try:
        from mkdocs.utils.yaml import yaml_load  # type: ignore
        with open(path, encoding="utf-8") as fh:
            yaml_load(fh)
        return
    except Exception:
        pass
    class _Loader(yaml.SafeLoader):
        pass
    _Loader.add_multi_constructor("tag:yaml.org,2002:python/name:", lambda *a: None)
    _Loader.add_multi_constructor("!!python/name:", lambda *a: None)
    with open(path, encoding="utf-8") as fh:
        yaml.load(fh, Loader=_Loader)

for path in YAML_FILES:
    if not path.exists():
        print(f"[skip] {path.relative_to(ROOT)} (not present)")
        continue
    try:
        if path.name == "mkdocs.yml":
            _load_mkdocs(path)
        else:
            with open(path, encoding="utf-8") as fh:
                yaml.safe_load(fh)
        print(f"[ok]   {path.relative_to(ROOT)}")
    except yaml.YAMLError as e:
        print(f"[fail] {path.relative_to(ROOT)}: {e}")
        failures.append(str(path))

def _strip_jsonc(text: str) -> str:
    text = re.sub(r"^\s*//.*$", "", text, flags=re.MULTILINE)
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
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
        json.loads(_strip_jsonc(path.read_text(encoding="utf-8")))
        print(f"[ok]   {path.relative_to(ROOT)} (jsonc)")
    except json.JSONDecodeError as e:
        print(f"[fail] {path.relative_to(ROOT)}: {e}")
        failures.append(str(path))

JSON_FILES = [
    ROOT / "package.json",
    ROOT / "examples/05_opencode_config.json",
    ROOT / "ci/stages.json",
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
        failures.append(str(path))

if failures:
    print(f"\n{len(failures)} file(s) failed to parse")
    sys.exit(2)
print("\nAll config files parse cleanly.")
'@

Set-Content -Path $pyScript -Value $pyCode -Encoding UTF8
Invoke-Ci @($env:PACKETFORGE_PY, $pyScript, $env:PACKETFORGE_REPO_ROOT)

Write-CiDone 'ci:validate-yaml'
