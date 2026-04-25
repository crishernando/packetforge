# Contributing to packetforge

Thank you for your interest in contributing! This project exists as a reference
implementation and welcomes issues, PRs, and trade-study challenges.

## Ground rules

1. **Deterministic behavior is a feature.** Tests must not depend on a live LLM. Use
   `MockAdapter` or `httpx.ASGITransport` against the in-process FastAPI app.
2. **Every public change updates docs.** If you add a public symbol, add a docstring that
   mkdocstrings can surface. If you change a contract, update `specs/openapi/gateway.yaml`
   and the affected JSON Schema in `specs/schemas/`.
3. **Every major design choice gets a trade study + ADR.** We use MADR format under
   `docs/adrs/`. Trade studies go in `docs/trades/` with Context, Options, Criteria,
   Scoring, Decision, Consequences.

## Dev setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pre-commit install        # optional
```

## Running the checks locally

```bash
ruff check src tests
ruff format --check src tests
mypy src
pytest -q
mkdocs build --strict
bash scripts/lint_openapi.sh   # requires npx / docker
```

## Pull-request checklist

- [ ] `ruff check` clean
- [ ] `mypy` clean
- [ ] `pytest -q` green (add/update tests for your change)
- [ ] `mkdocs build --strict` green
- [ ] If a public contract changed: OpenAPI + JSON Schema updated, Spectral passes
- [ ] If a new major choice was made: ADR + trade study added
- [ ] CHANGELOG entry under `[Unreleased]`

## Commit style

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
feat(gateway): add circuit-breaker cooldown jitter
fix(packet): strict-mode Jinja undefined raises, not silently renders
docs(adrs): add ADR-0011 on retry backoff strategy
```

## Reporting bugs

Please include: packetforge version, Python version, a minimal reproduction (ideally a
`pytest` case using `MockAdapter`), and expected vs observed behavior.
