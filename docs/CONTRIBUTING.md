# Contributing to neo-triage

Thanks for your interest. This document explains how to contribute to the project.

`neo-triage` is a research codebase. Scientific rigor and reproducibility matter more than feature velocity.

---

## Getting Started

### Prerequisites

- Python 3.12+
- Git
- ~20 GB free disk space (for development-mode data)
- Familiarity with: Python, numpy/polars, basic astronomy helpful but not required

### Local Development Setup

```bash
# Fork on GitHub, then:
git clone https://github.com/YOUR_USERNAME/neo-triage.git
cd neo-triage

# Add upstream
git remote add upstream https://github.com/ORIGINAL_OWNER/neo-triage.git

# Virtual environment
python3.12 -m venv .venv
source .venv/bin/activate

# Install with dev dependencies
pip install -e ".[dev,test]"

# Install pre-commit hooks
pre-commit install

# Verify
neo-triage doctor
make test
```

---

## How to Contribute

### Types of Contributions

We welcome:

- **Bug reports** — with reproduction steps
- **Bug fixes** — with tests proving the fix
- **Documentation improvements** — typos, clarity, missing sections
- **Performance improvements** — with benchmarks
- **New features** — preferably preceded by an RFC or issue discussion
- **Scientific corrections** — if you find an error in our methods or claims, please tell us

### Types We Don't Accept (Generally)

- Code style rewrites without functional improvement
- Aggressive refactoring without prior discussion
- Changes that break reproducibility of published results without an RFC
- Commercial marketing, spam, off-topic content

---

## Workflow

### 1. Find or File an Issue

- For bugs: search existing issues; file a new one with reproduction steps if not found
- For features: search; open a discussion first for large proposals
- For documentation: just open a PR; usually no issue needed

### 2. Discuss (for non-trivial changes)

For anything beyond a bug fix or small improvement:

- Open a GitHub Discussion or Issue to discuss the approach
- For architectural changes: write an RFC per [RFC_TEMPLATE.md](./11-governance/RFC_TEMPLATE.md)

### 3. Implement

- Create a branch from `main`: `git checkout -b fix/short-description`
- Write code + tests + docs
- Keep PRs small and focused (see [CODE_REVIEW.md §3.3](./11-governance/CODE_REVIEW.md))
- Follow existing patterns in the codebase

### 4. Test

```bash
# Quick checks
make check  # lint + type check

# Full tests
make test

# Including integration
pytest -m integration
```

### 5. Commit

Use conventional commits:

```
fix: correct sign error in ecliptic latitude feature

The ecliptic latitude was being computed with wrong sign for
southern-hemisphere objects. This affected ~15% of training
candidates. Regression test added.

Fixes #42
```

Prefixes: `fix:`, `feat:`, `perf:`, `refactor:`, `docs:`, `test:`, `chore:`, `ci:`.

### 6. Push & PR

- Push to your fork
- Open a PR against upstream `main`
- Fill the PR template fully
- Link to related issue/RFC

### 7. Review

- Respond to review feedback
- Push additional commits (don't force-push during review)
- Final squash-merge on approval

---

## Code Standards

Full spec: [CODE_REVIEW.md](./11-governance/CODE_REVIEW.md). Summary:

- Format: `ruff format`
- Lint: `ruff check`
- Types: `mypy src/`
- Tests: `pytest` passing; no flakes
- Coverage: don't regress
- Docstrings: Google-style, public API required
- No pickle in persisted artifacts (use safetensors/Parquet/JSON)
- Explicit imports; no `from x import *`

Pre-commit hooks enforce much of this.

---

## Testing Standards

- Unit tests for new logic (see [TEST_STRATEGY.md](./09-testing/TEST_STRATEGY.md))
- Integration tests if crossing module boundaries
- Property tests for invariants
- No network in unit tests
- Tests are deterministic (seed any randomness)

---

## Scientific Rigor

If your contribution affects scientific results:

- **State your methodology.** Don't just change numbers.
- **Include validation.** New claims require validation in the PR.
- **Document assumptions.** Explicitly.
- **Update the paper draft** (if applicable) or note it needs updating.
- **Preserve reproducibility.** `make reproduce` should still work (or the change should explicitly be a reproducibility-update release).

If your contribution is a correction, we will credit you in the paper / erratum.

---

## Documentation

When touching user-facing APIs, update:

- Docstrings (Google-style)
- User-facing docs in `docs/`
- Tutorial/examples if affected
- CHANGELOG for the next release

When changing architecture, update:

- The relevant design doc (TDD / SYSTEM_ARCHITECTURE / etc.)
- Diagrams if visual structure changed

---

## Communication

- **Bug reports:** GitHub Issues
- **Feature requests:** GitHub Discussions first
- **Questions:** GitHub Discussions
- **Security issues:** See [SECURITY_CONTROLS §3.3](./07-security/SECURITY_CONTROLS.md#33-vulnerability-disclosure)
- **General correspondence:** GitHub; author's email as last resort

**Response SLA (best effort, single maintainer):**
- Security: 7 days acknowledgment
- Bug reports: 2 weeks acknowledgment
- PRs: 2 weeks first review
- Feature requests: 1 month consideration

---

## Code of Conduct

We follow the Contributor Covenant. In brief:

- Be respectful and constructive
- Assume good intent
- Harassment of any kind is not tolerated
- Scientific disagreement is welcome; personal attacks are not

For incidents, contact the project maintainer (author).

---

## Licensing

`neo-triage` is MIT-licensed. By contributing, you agree your contributions are licensed under the same terms.

---

## Attribution

All contributors are credited:

- Code contributors: Git commit authorship + CONTRIBUTORS file
- Scientific contributors: acknowledgments in paper if significant
- Bug reporters: thanked in release notes
- Major contributors (e.g., new features, extensive review): may be listed as co-authors by invitation on follow-on papers

---

## Recognizing Non-Contributions

Things that are *not* contributions but we appreciate:

- Using the software and letting us know
- Citing the paper
- Reviewing the preprint
- Reporting real-world outcomes

---

## Questions?

Open a GitHub Discussion. We're happy to help new contributors get oriented.

---

**Thank you for making this better.**
