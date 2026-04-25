# Trade study: install strategy

## Question

How should packetforge install itself on developer machines and CI
runners across Linux, macOS and Windows, given that the project is
simultaneously a Python package, a documentation site, and a set of
shell-driven CI scripts?

## Options considered

### A. System-level packages (deb / rpm / msi)

- ✅ Familiar to ops, integrates with system update tooling.
- ❌ Requires admin / sudo; CI runners often lack it.
- ❌ Three packaging pipelines to maintain.
- ❌ Disagrees with the ADR-0020 cross-platform parity goal.

### B. `pipx` (or plain `pip --user`)

- ✅ Zero ceremony for the Python CLI.
- ❌ Does not materialize the repo source tree, which the modular docs
  linter, opencode tuning, and ci/scripts/* shells all need.
- ❌ Doesn't help Windows users on a fresh machine.

### C. Home-anchored install — *chosen*

- ✅ Per-user, no privileges, identical layout on every OS.
- ✅ Single `APP_HOME` knob; default `~/.packetforge` is universal.
- ✅ `INSTALL_MODE=link|copy|auto` covers both "developer hacking"
  (link) and "frozen CI snapshot" (copy).
- ✅ ACID `install.json` makes the install observable and uninstall
  safe.
- ❌ Users still need to add `$APP_HOME/bin` to `PATH` themselves —
  acceptable because shell-rc mutations are forbidden by ADR-0020.

## Decision

Option C. See ADR-0032 for the canonical specification.

## Trade-offs accepted

- We deliberately keep the install scripts dumb — all logic lives in
  `packetforge.install.home_anchor`. That centralizes the contract that
  bash and PowerShell must agree on.
- We do **not** auto-PATH the launcher. Users get a one-line printed
  hint at the end of install, and the modular procedure
  `proc-installing-via-home-anchor.adoc` covers the manual step.
