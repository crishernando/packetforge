# ADR-0032: Home-anchored install

## Status

Accepted — 2026-04-25.

## Context

packetforge ships as a Python distribution but is also driven from shell
scripts, CI templates, and an OpenCode integration that all need to find
the project consistently — across Linux, macOS and Windows, on both
developer laptops and CI runners. Hard-coded `/opt/packetforge` or
`Program Files\packetforge` paths force admin privileges, fight every
sandbox, and disagree across OSes.

## Decision

We adopt a **home-anchored install** convention:

- The single environment variable `APP_HOME` resolves the install root.
- The default is `~/.packetforge` (POSIX) and `%USERPROFILE%\.packetforge`
  (Windows). Both expand to the same directory shape.
- An `INSTALL_MODE=link|copy|auto` knob picks between symlinking the
  source tree or copying it. `auto` resolves to `link` on POSIX and
  `copy` on Windows because Windows symlinks need developer mode or
  admin.
- A `CIMode` flag (or any of `CI`, `GITHUB_ACTIONS`, `GITLAB_CI`)
  silences interactive prompts.
- After install, `$APP_HOME/config/install.json` is written **atomically**
  (temp file + `os.replace`) and contains the resolved `app_home`,
  `source`, `mode`, `version`, `installed_at`, `platform`, `ci` and
  `bin_dir` fields.
- All install logic lives in `packetforge.install.home_anchor`. The
  `scripts/*.{sh,ps1}` files are thin wrappers that shell out to this
  module so Linux, macOS and Windows agree byte-for-byte on layout.

## Layout

```
$APP_HOME/
  ├── src/                  symlink (link mode) or copy (copy mode) of repo
  ├── bin/
  │   ├── packetforge       POSIX launcher shim
  │   └── packetforge.cmd   Windows launcher shim
  └── config/
      └── install.json      ACID-written record
```

## Consequences

- **No admin privileges** are required to install on any supported OS.
- **Per-user** installs make multi-tenant CI runners trivial.
- **Idempotent**: running `update.sh`/`update.ps1` re-resolves and
  rewrites the record atomically.
- **Uninstall is safe**: `uninstall.sh`/`uninstall.ps1` refuse to touch
  any directory that lacks an `install.json` unless the user passes
  `--force` / `-Force`.
- The `bin/` shim is added to `PATH` by the user; we do **not** modify
  shell rc files. ADR-0020 (cross-platform shell parity) forbids us from
  shipping invisible mutations.

## Alternatives considered

- `pipx`: works for the Python entry point but loses the source tree
  needed by the modular docs, opencode and gateway tooling.
- System-level packages (deb/rpm/msi): require admin and disagree
  across distros. Re-evaluate if and when a packaged release becomes
  necessary; that ADR will supersede this one.
