# Contributing to neo-triage

Thank you for your interest in `neo-triage`. This document describes how to
contribute to the project.

> **Status note:** As of April 2026, this is a solo research project in
> pre-alpha state. Outside contributions are welcome but coordination should
> happen via GitHub Issues before significant work begins. Once the v1.0 OSS
> package ships (target Jan 2027), the contribution model will broaden.

---

## Code of conduct

Be civil. Disagree about technical content; engage with the strongest
version of others' positions; do not attack people.

---

## Development setup

```bash
git clone https://github.com/Ricko12vPL/neo-triage
cd neo-triage
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pre-commit install  # if pre-commit config is present
```

Verify your install:

```bash
pytest tests/unit -v        # should pass
ruff check src tests        # should be clean
mypy src                    # should be clean
```

---

## Documentation-first

This project follows the canonical 35-document specification in `docs/`.
Before writing code, locate the relevant docs:

| Working on | Read first |
|---|---|
| New ingestion connector | `docs/02-design/TDD.md` §5.1, `docs/04-data/INGESTION.md` |
| Storage / schema changes | `docs/04-data/DATA_MODEL.md` |
| Bayesian model | `docs/05-ml/MODEL_CARD.md`, `docs/05-ml/TRAINING.md` |
| Optimizer | `docs/02-design/TDD.md` §5.5 |
| Simulator | `docs/02-design/TDD.md` §5.6 |
| API surface | `docs/06-api/API_SPEC.md` |

Code that contradicts the docs requires a documented deviation. Add an ADR
in `docs/02-design/DESIGN_DECISIONS.md` (or a superseding RFC if the change
is large).

---

## Git workflow

### Branches

- `main` — releases only; protected
- `feat/<short-name>` — feature branches
- `fix/<short-name>` — bug fixes
- `docs/<short-name>` — documentation-only changes

### Commit messages

Conventional commits format:

```
<type>(<scope>): <subject>

<body>

<footer>
```

Types: `feat`, `fix`, `docs`, `test`, `refactor`, `chore`, `perf`, `style`.

Example:

```
feat(ingestion): add JPL SBDB connector

Implements the first concrete Connector subclass per TDD §5.1.
Pulls all NEOs from the JPL Small-Body Database via the public
sbdb_query API. Includes unit tests (mocked HTTP) and an opt-in
integration test (marked `@pytest.mark.network`).

Refs: TDD-§5.1, INGESTION.md JPL section
```

### Pull requests

- Reference the relevant document section(s) in the PR description
- Ensure CI passes
- Update CHANGELOG.md under [Unreleased]
- Squash-merge by default

---

## Testing requirements

Per `docs/09-testing/TEST_STRATEGY.md`:

- **Unit tests:** ≥ 80% line coverage on new code in `src/neo_triage/`
- **Property tests** (`hypothesis`): for any function with discoverable invariants
- **Integration tests:** new ingestion connectors get an end-to-end test with mocked HTTP
- **Network-dependent integration tests:** mark with `@pytest.mark.network`; opt-in only

Run:

```bash
pytest tests/unit                   # fast, no network
pytest tests/integration -m "not network"  # fast, mocked
pytest tests/integration -m network # slow, real HTTP
```

---

## Code style

- **Formatting:** `ruff format` (no negotiation)
- **Linting:** `ruff check` (errors must be fixed; warnings discussed in PR)
- **Type hints:** required for all public functions; encouraged for private
- **Docstrings:** Google style; required for all public functions, classes,
  modules
- **Line length:** 100 chars (relaxed from 80 because we use long
  astronomical expressions)

Pre-commit hooks (when `.pre-commit-config.yaml` is added) handle
formatting + linting automatically.

---

## Adding a new ingestion connector

The recipe for adding a new data source connector:

1. **Read first:**
   - `docs/02-design/TDD.md` §5.1
   - `docs/04-data/INGESTION.md` (specifically the section for your source)
   - `docs/04-data/DATA_MODEL.md` for the target schema

2. **Create the connector module:**
   - Path: `src/neo_triage/ingestion/<org>/<source>.py`
   - Subclass `neo_triage.ingestion.base.Connector`
   - Set class attributes: `source_name`, `source_url`, `update_frequency`
   - Implement `fetch()`, `parse()`, `validate()`
   - Use `tenacity` for retry; respect rate limits per `docs/04-data/INGESTION.md`

3. **Add tests:**
   - `tests/unit/test_<source>.py` — mocked HTTP, exercise parse + validate
   - Optional: integration test marked `@pytest.mark.network`

4. **Document:**
   - Module docstring referencing TDD section
   - Update `docs/04-data/INGESTION.md` if behavior differs from doc
   - CHANGELOG.md entry

5. **Wire up:**
   - Update `src/neo_triage/ingestion/<org>/__init__.py` to export
   - If adding a CLI command: `src/neo_triage/cli/main.py`

Existing connector to use as template: `src/neo_triage/ingestion/jpl/sbdb.py`.

---

## Reviewing this project

If you're reviewing this work for academic or hackathon purposes:

- The hackathon submission is a separate repository: [neo-triage-hack](https://github.com/Ricko12vPL/neo-triage-hack)
- This repository is the research-grade follow-up
- The 35 documents in `docs/` were authored 2026-04-17 (4 days before hackathon kickoff)
- Architecture diverges from hackathon submission deliberately (ADR-011)

For domain expert review of the scientific approach, the most useful
documents are:

- `docs/00-overview/EXECUTIVE_SUMMARY.md` (2-page summary)
- `docs/02-design/TDD.md` (canonical design)
- `docs/05-ml/MODEL_CARD.md` (Bayesian model spec)

---

## Questions

Open a GitHub Issue. For broader discussion, planetary defense email
contacts in `docs/01-product/USER_RESEARCH.md` are appropriate channels.
