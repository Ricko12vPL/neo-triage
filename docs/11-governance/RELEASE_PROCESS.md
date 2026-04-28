# Release Process: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |

How versioned releases of `neo-triage` are prepared, validated, and published.

---

## 1. Versioning Policy

**Semantic Versioning 2.0** (`MAJOR.MINOR.PATCH`):

- **MAJOR** — Breaking changes to public API (classifier.predict, optimizer.allocate, schema, CLI)
- **MINOR** — Additive features, backward-compatible
- **PATCH** — Bug fixes, no API changes

**Pre-release tags:** `0.x.y` for pre-1.0 (may break anything), `-alpha.N`, `-beta.N`, `-rc.N` for prerelease.

**Model versioning** is decoupled from code: code `v1.3.0` may load model `v1.0` via compatibility layer.

---

## 2. Release Cadence

| Type | Cadence |
|------|---------|
| Patch | As needed (within days of bug fix) |
| Minor | ~quarterly once mature |
| Major | Only when breaking changes justified |
| Model retraining | As new data justifies (~every 6 months post-release) |

v0.x is "move fast"; v1.0 onward is disciplined.

---

## 3. Release Artifacts

Every release produces:

1. **Git tag** `vX.Y.Z` on main branch
2. **GitHub Release** with notes, binaries, checksums
3. **PyPI package** (publicly installable)
4. **Docker image** tagged `X.Y.Z` on GHCR
5. **Documentation site** updated
6. **Zenodo DOI** (for v1.0 and major milestones; provides citable reference)

---

## 4. Pre-Release Checklist

### 4.1 All Releases

- [ ] All CI passing on main
- [ ] `ruff check`, `mypy`, `pytest` clean
- [ ] Coverage has not regressed
- [ ] `pip-audit` reports no critical vulnerabilities
- [ ] CHANGELOG.md updated with version + date + notes
- [ ] Version number updated in:
  - [ ] `pyproject.toml`
  - [ ] `src/neo_triage/__version__.py`
  - [ ] Docs site version switcher

### 4.2 Minor and Major Releases (Additional)

- [ ] `make reproduce` passes on clean environment
- [ ] Documentation site builds cleanly
- [ ] API reference is current
- [ ] Migration guide written (if any deprecations or breaks)
- [ ] Model compatibility matrix updated

### 4.3 Major Releases (Additional)

- [ ] RFC for the breaking change accepted
- [ ] Deprecation warnings were issued ≥ 1 minor version in advance
- [ ] Migration tooling (if needed) provided
- [ ] Announced in advance (discussions + changelog)

### 4.4 v1.0 Specifically

- [ ] Paper accepted by journal
- [ ] Dataset published on Zenodo with DOI
- [ ] Documentation complete and polished
- [ ] CITATION.cff finalized
- [ ] First-time-user tutorial tested on clean environment
- [ ] Security review complete
- [ ] Privacy review complete

---

## 5. Release Procedure

### 5.1 Prepare

```bash
# Fresh clone (verify it works from nothing)
git clone https://github.com/.../neo-triage.git neo-triage-release
cd neo-triage-release

# Ensure on main
git checkout main
git pull

# Run full checks
make check
make test
make reproduce --figures-only  # Fast sanity
```

### 5.2 Bump Version

```bash
# Edit pyproject.toml
# version = "0.1.0" → "0.2.0"

# Edit src/neo_triage/__version__.py
# __version__ = "0.2.0"

# Update CHANGELOG.md
# Add section with release notes
```

### 5.3 Commit & Tag

```bash
git add pyproject.toml src/neo_triage/__version__.py CHANGELOG.md
git commit -m "Release v0.2.0"
git tag -a v0.2.0 -m "Release v0.2.0

Highlights:
- Feature X
- Bug fix Y
- See CHANGELOG for full details"
```

### 5.4 Build

```bash
# Clean previous builds
rm -rf dist/ build/

# Build sdist and wheel
python -m build

# Verify
twine check dist/*
```

### 5.5 Test Install on Clean Environment

```bash
# In a separate directory / container
python -m venv test_venv
source test_venv/bin/activate
pip install dist/neo_triage-0.2.0-py3-none-any.whl

# Smoke test
neo-triage --version
neo-triage doctor
python -c "import neo_triage; print(neo_triage.__version__)"

deactivate
```

### 5.6 Publish

```bash
# Push to origin
git push origin main
git push origin v0.2.0

# Upload to PyPI
twine upload dist/*

# GitHub Release
gh release create v0.2.0 \
  dist/neo_triage-0.2.0-py3-none-any.whl \
  dist/neo_triage-0.2.0.tar.gz \
  --notes-file RELEASE_NOTES_v0.2.0.md
```

### 5.7 Docker Image (if applicable)

```bash
# Build
docker build -t ghcr.io/$USER/neo-triage:0.2.0 .
docker tag ghcr.io/$USER/neo-triage:0.2.0 ghcr.io/$USER/neo-triage:latest

# Push
docker push ghcr.io/$USER/neo-triage:0.2.0
docker push ghcr.io/$USER/neo-triage:latest
```

### 5.8 Post-Release

- [ ] Verify package installs from PyPI: `pip install neo-triage==0.2.0`
- [ ] Verify docs site updated
- [ ] Announce (for minor/major): GitHub Discussions, social media
- [ ] Update any downstream consumers if aware

---

## 6. Hotfix / Patch Procedure

For urgent fixes (security issue, critical bug):

```bash
# Branch from latest tag, not main
git checkout -b hotfix-0.2.1 v0.2.0

# Cherry-pick or write fix
git cherry-pick <commit>

# Update version to 0.2.1
# Tag, build, publish as above
```

Then:
- Merge hotfix back to main
- Ensure fix propagated forward

---

## 7. Yanking a Release

If a release is discovered to be broken:

```bash
# PyPI: mark as yanked (install still works if pinned, but discouraged)
twine yank neo-triage==0.2.0 --reason="..."

# GitHub Release: mark as pre-release and add warning
gh release edit v0.2.0 --prerelease

# Docker Hub / GHCR: tag cannot be yanked; add NEWER tag with fix
# Update latest to point away from the broken version
```

Publish a release-notes advisory explaining the issue and fix.

---

## 8. Model Release Procedure

Models have a separate release flow (different cadence, different audience).

### 8.1 Model Version Tag

`model-vX.Y.Z` — independent of code version.

### 8.2 Artifacts Released

- `checkpoint.safetensors` (weights)
- `config.json` (hyperparameters, architecture)
- `training_data.json` (data version + split)
- `metrics.json` (validation + test metrics)
- `MODEL_CARD.md` (snapshot of current model card)
- SHA-256 checksum file

### 8.3 Publication

- GitHub Release under the repo: `model-v1.0`
- Optionally: Hugging Face Model Hub (if we go that route)
- Zenodo for major model versions

### 8.4 Code Compatibility

Matrix maintained in `docs/compatibility.md`:

| Model Version | Code Version Supported |
|---------------|----------------------|
| model-v1.0 | code 1.0.0 - 1.4.x |
| model-v1.1 | code 1.2.0 - 1.4.x |
| model-v2.0 | code 2.0.0+ |

---

## 9. Dataset Release Procedure

Datasets use Zenodo for DOI-backed citations.

### 9.1 Prepare

- Clean and validate the dataset
- Write dataset card (what's included, licenses, caveats)
- Generate SHA-256 checksums
- Package as a single `.zip`

### 9.2 Publish

- Upload to Zenodo
- Fill metadata (authors, license CC-BY-4.0, keywords, related work)
- Submit for DOI
- Add DOI to repo README

### 9.3 Version Dataset

Zenodo supports dataset versioning:
- v1.0 → first release
- v1.1 → additive / corrections
- v2.0 → schema changes

---

## 10. Release Notes Template

```markdown
# neo-triage v0.2.0 — 2026-04-17

## Highlights

- [Headline feature or fix]

## New Features

- FEAT: Added support for X (issue #N)
- FEAT: ...

## Improvements

- PERF: Reduced inference latency by Y% (...)
- IMPR: Improved validation error messages

## Bug Fixes

- FIX: Correct handling of Z in edge case (issue #M)

## Breaking Changes

(only for major)
- BREAK: [description] — see migration guide at `docs/migration-vX.md`

## Deprecations

- DEPRECATE: Function `foo()` — use `bar()` instead. Removal in v1.0.

## Documentation

- DOCS: Expanded section on Y
- DOCS: New tutorial for Z

## Internal

- INTERNAL: Refactor of X subsystem
- CI: Added check for W

## Contributors

- [Name] — [contribution]

## Artifacts

- PyPI: https://pypi.org/project/neo-triage/0.2.0/
- Docker: `ghcr.io/.../neo-triage:0.2.0`
- GitHub Release: https://github.com/.../releases/tag/v0.2.0
- Full changelog: https://github.com/.../compare/v0.1.0...v0.2.0
```

---

## 11. Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-04-17 | Initial release process |
