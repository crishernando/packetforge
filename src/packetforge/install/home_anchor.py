"""Home-anchor resolution and install record management.

This module is the single source of truth for *where* packetforge installs
itself on a user's machine. The shell and PowerShell installers shell out
here so that Linux/macOS and Windows agree byte-for-byte on:

* the resolved ``APP_HOME`` directory,
* the install mode classification (``link`` / ``copy`` / ``auto``),
* the on-disk shape of ``$APP_HOME/config/install.json``.

ADR-0032 (home-anchored install) is the authoritative spec.
"""

from __future__ import annotations

import dataclasses
import json
import os
import platform
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

APP_HOME_ENV = "APP_HOME"
DEFAULT_APP_HOME_NAME = ".packetforge"
INSTALL_RECORD_RELPATH = "config/install.json"
SUPPORTED_MODES = ("link", "copy", "auto")


@dataclasses.dataclass(frozen=True)
class InstallRecord:
    """On-disk install record. Written atomically to install.json."""

    app_home: str
    source: str
    mode: str  # link | copy
    version: str
    installed_at: str
    platform: str
    ci: bool
    bin_dir: str

    def to_dict(self) -> dict[str, Any]:
        return dataclasses.asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "InstallRecord":
        return cls(
            app_home=str(data["app_home"]),
            source=str(data["source"]),
            mode=str(data["mode"]),
            version=str(data["version"]),
            installed_at=str(data["installed_at"]),
            platform=str(data["platform"]),
            ci=bool(data.get("ci", False)),
            bin_dir=str(data.get("bin_dir", "")),
        )


def default_app_home() -> Path:
    """Return the platform-appropriate default APP_HOME path.

    On every supported platform this is ``~/.packetforge`` — the home anchor
    is intentionally identical across OSes to keep documentation, runbooks
    and uninstall instructions uniform.
    """

    return Path.home() / DEFAULT_APP_HOME_NAME


def resolve_app_home(env: Optional[dict[str, str]] = None) -> Path:
    """Resolve APP_HOME from env (or os.environ) with the documented default.

    Empty strings are treated as unset to avoid surprising users who export
    ``APP_HOME=`` to "clear" the variable.
    """

    source = env if env is not None else os.environ
    raw = (source.get(APP_HOME_ENV) or "").strip()
    if not raw:
        return default_app_home()
    return Path(raw).expanduser().resolve()


def classify_mode(requested: str, *, posix: Optional[bool] = None) -> str:
    """Classify the requested install mode into ``link`` or ``copy``.

    ``auto`` resolves to ``link`` on POSIX systems where symlinks are cheap
    and to ``copy`` on Windows where developer-mode/admin is often required
    for symlinks.
    """

    if requested not in SUPPORTED_MODES:
        raise ValueError(
            f"unsupported INSTALL_MODE={requested!r}; "
            f"expected one of {SUPPORTED_MODES}"
        )
    if requested != "auto":
        return requested
    is_posix = os.name == "posix" if posix is None else posix
    return "link" if is_posix else "copy"


def _atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix=".install-", suffix=".json", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2, sort_keys=True)
            fh.write("\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_path, path)
    except Exception:
        # Best-effort cleanup; never mask the original exception.
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def write_install_record(
    app_home: Path,
    *,
    source: Path,
    mode: str,
    version: str,
    ci: bool,
    bin_dir: Optional[Path] = None,
) -> InstallRecord:
    """Write the install record atomically and return it."""

    record = InstallRecord(
        app_home=str(app_home),
        source=str(source),
        mode=mode,
        version=version,
        installed_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        platform=platform.platform(),
        ci=bool(ci),
        bin_dir=str(bin_dir) if bin_dir else "",
    )
    target = app_home / INSTALL_RECORD_RELPATH
    _atomic_write_json(target, record.to_dict())
    return record


def read_install_record(app_home: Path) -> Optional[InstallRecord]:
    """Read the install record from APP_HOME, or None if not present."""

    target = app_home / INSTALL_RECORD_RELPATH
    if not target.is_file():
        return None
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return InstallRecord.from_dict(data)


def main(argv: Optional[list[str]] = None) -> int:
    """Tiny CLI used by the shell/PowerShell installers.

    Usage::

        python -m packetforge.install.home_anchor resolve
        python -m packetforge.install.home_anchor mode <link|copy|auto>
        python -m packetforge.install.home_anchor record <APP_HOME> <SOURCE> <MODE> <VERSION> <CI>
        python -m packetforge.install.home_anchor show <APP_HOME>
    """

    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        print(__doc__ or "", file=sys.stderr)
        return 2

    cmd, *rest = args
    if cmd == "resolve":
        print(resolve_app_home())
        return 0
    if cmd == "mode":
        if len(rest) != 1:
            print("usage: mode <link|copy|auto>", file=sys.stderr)
            return 2
        print(classify_mode(rest[0]))
        return 0
    if cmd == "record":
        if len(rest) < 5:
            print("usage: record <APP_HOME> <SOURCE> <MODE> <VERSION> <CI>", file=sys.stderr)
            return 2
        app_home, source, mode, version, ci = rest[:5]
        bin_dir = Path(rest[5]) if len(rest) >= 6 and rest[5] else None
        rec = write_install_record(
            Path(app_home).expanduser(),
            source=Path(source).expanduser(),
            mode=classify_mode(mode),
            version=version,
            ci=ci.lower() in ("1", "true", "yes", "on"),
            bin_dir=bin_dir,
        )
        print(json.dumps(rec.to_dict(), sort_keys=True))
        return 0
    if cmd == "show":
        if len(rest) != 1:
            print("usage: show <APP_HOME>", file=sys.stderr)
            return 2
        rec = read_install_record(Path(rest[0]).expanduser())
        if rec is None:
            return 1
        print(json.dumps(rec.to_dict(), sort_keys=True))
        return 0

    print(f"unknown command: {cmd}", file=sys.stderr)
    return 2


if __name__ == "__main__":  # pragma: no cover - CLI shim
    raise SystemExit(main())
