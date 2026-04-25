# ADR-0027: Cross-Platform Parity (Bash + PowerShell)

- Status: Accepted
- Date: 2026-04-25

## Context

packetforge ships CI scripts as `.sh` files; many users run Windows where bash is only available through Git Bash or WSL. WSL is forbidden in this project (build reproducibility).

## Decision

Every `.sh` script in `ci/scripts/` must have a `.ps1` sibling targeting PowerShell 7+. The `validate_parity` script enforces this in CI. WSL references (`wsl`, `wsl.exe`, `wsl --`) are forbidden anywhere in the repo and are grep-checked by `validate_parity`.

## Consequences

- Doubles the surface area of CI scripts; mitigated by keeping them thin (most are 5–15 lines that invoke `python -m packetforge ...`).
- Windows-native developers get first-class CI parity without WSL.
- The parity check is itself cross-platform (a `.sh` and `.ps1` both implementing the same parity rule).
