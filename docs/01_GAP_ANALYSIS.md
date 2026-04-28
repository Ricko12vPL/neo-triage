# Gap Analysis: hackathon submission → papers project

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT — initial version for Phase 1 launch |
| **Last Updated** | 2026-04-27 |
| **Source documents** | `neo-triage-hack` repo (current state), `neo-triage-docs/` 35 docs from 2026-04-17 |
| **Purpose** | Per-component mapping: what hackathon submission has vs what papers project requires, with time estimates and decision matrix |

---

## Executive view

Hackathon submission and papers project share domain (NEO triage) but are **architecturally distinct systems**. Approximately 60-70% of code requires rewriting; approximately 30-40% can be reused with adaptation.

**Total estimated work to reach papers project state**: ~144h spread across 18 weeks at 8h/week, matching PRD §1.6 ("~18 weeks full-scope effort, amortized across other commitments").

---

## Component-level gap matrix

### 1. Bayesian Classifier

**Hackathon current state:**
- LightGBM ranker trained on synthetic features (~3 minutes per cycle)
- Isotonic calibration via scikit-learn `IsotonicRegression`
- Top-200 review by Claude Opus 4.7 with adaptive thinking + tool_use → DISSENT mechanism
- 5 verdict classes via tool_use schema: CONCUR / PARTIAL_CONCUR / DISSENT
- ~700 LOC backend Python

**Papers project requirement (Model Card, TDD §5.4):**
- 4-level hierarchical Bayesian model in `numpyro`:
  - Level 1: Population prior (NEOMOD3 for NEOs, MPCORB density for MBAs)
  - Level 2: Tracklet likelihood (class-conditional distributions)
  - Level 3: Cross-survey context likelihood (NOVEL contribution)
  - Level 4: Environmental modulation
- Training: NUTS sampler via `numpyro` (hours, offline)
- Serving: amortized variational posterior or lookup table (≤100ms)
- Calibrated uncertainty: ECE < 0.05
- ~1500-2500 LOC estimated

**Gap classification: COMPLETE REWRITE**

**What carries over**: feature definitions (digest2 categories, magnitude, rate of motion), evaluation metrics framework, isotonic calibration as comparison baseline.

**What's new**: numpyro hierarchy, MCMC training pipeline, variational posterior for serving, calibration evaluation framework, NEOMOD3 prior integration.

**Estimated effort**: 30-40h (≈4-5 weeks at 8h/week)

**Critical dependency**: Need successful local install of `numpyro` + JAX with GPU support before starting. **Gate 0 task.**

---

### 2. LLM expert reasoning

**Hackathon current state:**
- Claude Opus 4.7 expert review of top-200 candidates per cycle
- Tool use schema for structured verdicts
- DISSENT mechanism — LLM can override classifier
- SHA-256 cached responses, 15-min TTL
- $22 of $500 budget consumed across 320+ cycles

**Papers project requirement:**
- **NOT included in 35 docs.** ADR-001 explicitly favors hierarchical Bayesian over deep learning specifically because "calibrated uncertainty is a hard requirement" and "LLM dependency would harm reproducibility".

**Gap classification: ARCHITECTURAL DEPARTURE**

**Decision required**: Do we
- (a) Drop LLM entirely from papers project (faithful to 35 docs)?
- (b) Add LLM as *optional* 5th level (hybrid system, requires new ADR-011)?
- (c) Keep LLM in companion paper, exclude from primary?

**My recommendation**: Option (a) — faithful to 35 docs. The DISSENT pattern shipped in hackathon submission stays as portfolio piece. Papers project pursues pure Bayesian for scientific contribution clarity. **Mention LLM-augmented variants as future work in paper §6** but don't include in main contribution.

**Estimated effort to drop**: 0h (already absent from 35 docs).

---

### 3. Storage

**Hackathon current state:**
- PostgreSQL on Railway (managed)
- ~50 MB working set
- Live tracklets + agent decisions + cost ledger

**Papers project requirement (TDD §5.2, ADR-002):**
- Parquet lakehouse on local filesystem
- ~35 GB (raw + processed + features)
- Versioned by retrieval date (`v=YYYY-MM-DD`)
- Schema governance via Polars/PyArrow schemas
- Single-writer assumption, immutable raw data

**Gap classification: REPLACE**

**What carries over**: Pydantic schemas can adapt to PyArrow schemas (similar mental model), data validation patterns.

**What's new**: filesystem layout (raw/processed/features hierarchy), version management, manifest sidecar files, schema registry.

**Estimated effort**: 8-12h (Phase 1 task)

---

### 4. Data ingestion

**Hackathon current state:**
- Live MPC NEOCP polling (2-min cycles, HTML scrape)
- 1 source: MPC NEOCP

**Papers project requirement (PRD §2.1, TDD §5.1):**
- 11+ data sources via Connector ABC pattern:
  - MPC MPCORB, NEOCP history, observations, pointings
  - JPL SBDB, CAD, Scout, Fireballs
  - NEOWISE PDS diameters
  - NASA DONKI space weather
  - NOAA SWPC solar indices
- Each connector: fetch → parse → validate → store → record provenance
- Rate limiting respect (NASA 1000 req/hr, MPC 1 req/sec)
- SHA-256 manifest tracking

**Gap classification: MASSIVE EXPANSION**

**What carries over**: HTTP fetch patterns, error handling, retry logic.

**What's new**: 10 new connectors, Connector ABC base class, Provenance manifest system, rate limiting framework.

**Estimated effort**: 30-40h (Phase 1 main work)

---

### 5. Cross-survey context features

**Hackathon current state:**
- **Not implemented.** Hackathon classifier uses only tracklet-local features.

**Papers project requirement (TDD §5.3.2, MODEL_CARD F-X family):**
- Sky coverage HEALPix reconstruction (NSIDE=64, ~1 deg²)
- Per-night per-survey limiting magnitude maps
- Cross-match engine (NEOCP → MPC final dispositions)
- "Would have been seen if MBA" probability calculation
- This is the **NOVEL CONTRIBUTION** of the paper

**Gap classification: COMPLETELY NEW**

**Estimated effort**: 20-30h (Phase 1 critical path; this is what makes the paper publishable)

---

### 6. Optimization framework

**Hackathon current state:**
- **Not implemented.** No follow-up scheduling logic.

**Papers project requirement (TDD §5.5, ADR-004):**
- Integer Linear Program via `PuLP + CBC` (exact for small problems)
- Greedy heuristic with provable bounds (large/LSST scale)
- Per-candidate per-telescope value function: V = I × B × U / C
- Observability constraints (airmass, elongation, lunation, magnitude)
- Target: solution within 2% of optimum in ≤60s for realistic scenarios

**Gap classification: COMPLETELY NEW**

**Estimated effort**: 16-24h (Phase 2)

---

### 7. Simulation harness

**Hackathon current state:**
- **Not implemented.** Live data only.

**Papers project requirement (TDD §5.6, PRD §2.1 FR-5):**
- 3 simulation modes:
  - Historical replay (re-process past nights)
  - LSST scenarios (Rubin-shaped synthetic streams)
  - Stress tests (parameter sweeps)
- Components: candidate_generator, observation_model, orbit_evolution, weather_model, metrics
- Rubin candidate distribution from Wagg et al. 2024

**Gap classification: COMPLETELY NEW**

**Estimated effort**: 16-20h (Phase 3)

---

### 8. Cross-validation against production systems

**Hackathon current state:**
- Live cross-validation: JPL Sentry-II + ESA Aegis + JPL CAD
- Concurrence/dissent badges in UI
- Real-time API queries to all 3 systems

**Papers project requirement:**
- Cross-validation is **not a primary feature** in 35 docs. Sentry/Aegis are listed as data sources (DATA_MODEL.md §1.1) but not integrated as runtime cross-validation pattern.

**Gap classification: REUSE WITH ADAPTATION**

**What carries over**: API client logic, parsing for Sentry-II + Aegis (already battle-tested in hackathon).

**What changes**: Cross-validation moves from runtime UI feature to static dataset enrichment (each NEOCP candidate gets cross-referenced once during ingestion).

**Estimated effort**: 4-6h (port hackathon code as ingestion connectors)

---

### 9. Imminent Impactors Library

**Hackathon current state:**
- 6 historically verified pre-impact predictions catalog
- Real ESA YR4 corridor reproduction
- IMPACTORS tab in UI

**Papers project requirement:**
- **Not in 35 docs.** Could be added as supplementary dataset.

**Gap classification: REUSE AS DATASET RELEASE**

**Decision**: Imminent Impactors Library becomes **supplementary dataset on Zenodo** alongside the paper. Zero rewrite, just package the existing catalog as Parquet + manifest + DOI.

**Estimated effort**: 4-6h (Phase 4 / launch)

---

### 10. UI / frontend

**Hackathon current state:**
- React 19 + TypeScript + Tailwind v4 frontend
- Three.js Sky View + Orbit View
- Live demo at neo-triage-hack.vercel.app
- ~5,000 LOC

**Papers project requirement (PRD §5.1):**
- **Python API primary** (researcher-facing)
- CLI via `typer` (operators)
- Jupyter notebooks (paper figure reproducibility)
- **Web dashboard explicitly out of scope for v1** (PRD §1.5)

**Gap classification: NOT RELEVANT FOR V1**

**Decision**: Hackathon frontend stays as portfolio piece at neo-triage-hack.vercel.app. Papers project v1 has no frontend. v2 may add.

**Estimated effort**: 0h (intentionally excluded)

---

### 11. Tests

**Hackathon current state:**
- 156 backend tests passing
- 30 E2E Playwright tests
- pytest + Vitest

**Papers project requirement (TEST_STRATEGY.md):**
- Unit tests (≥80% coverage on critical modules)
- Property-based tests via `hypothesis`
- Integration tests with fixture data
- Paper reproducibility tests (`make reproduce-paper`)
- Calibration validation tests

**Gap classification: REUSE FRAMEWORK + EXPAND**

**What carries over**: pytest setup, fixture patterns, mocked Anthropic SDK pattern (NN-08 from hackathon).

**What's new**: hypothesis property tests for schema invariants, calibration test suite, paper reproducibility automation.

**Estimated effort**: 8-12h (incremental across all phases)

---

### 12. CI/CD

**Hackathon current state:**
- Vercel auto-deploy (frontend, broken webhook)
- Railway auto-deploy (backend)
- Manual deploys

**Papers project requirement (RELEASE_PROCESS.md):**
- GitHub Actions for: lint (ruff + mypy), unit tests, integration tests, docs build
- Tagged releases with PyPI publish
- Semantic versioning
- Docker image for reproducibility

**Gap classification: NEW SETUP**

**Estimated effort**: 6-8h (Phase 1)

---

### 13. Documentation

**Hackathon current state:**
- README.md (updated post-hackathon to reflect submission)
- 8 verification reports
- LICENSE (MIT)
- CHANGELOG.md

**Papers project requirement:**
- All 35 docs from 17.04 (you have these — but currently in DRAFT status)
- MkDocs site rendering all docs
- API docs auto-generated from docstrings via mkdocstrings
- Paper LaTeX source

**Gap classification: HAVE BUT NEED ACTIVATION**

**What carries over**: All 35 docs are already written.

**What's new**: MkDocs configuration, GitHub Pages deploy, docstring discipline as code is written.

**Estimated effort**: 4-6h (one-time setup, then incremental)

---

### 14. Paper artifacts

**Hackathon current state:**
- **Not started.**

**Papers project requirement:**
- LaTeX manuscript (PSJ class)
- All figures reproducible from `neo_triage.plotting` module
- Bibliography in BibTeX
- Cover letter for journal submission
- ~30-50 pages

**Gap classification: COMPLETELY NEW**

**Estimated effort**: 30-50h (Phases 3-4, October-November 2026)

---

## Total work estimate by phase

| Phase | Components | Estimated hours | Calendar (8h/week) |
|---|---|---|---|
| **Phase 0** (Reality check) | Vereš data access, numpyro install, NEOMOD3 access | 4-6h | 1 week |
| **Phase 1** (May-June 2026) | Storage, ingestion, cross-survey features, sky coverage | 60-80h | 8-10 weeks |
| **Phase 2** (Jul-Aug 2026) | numpyro classifier, calibration, ILP optimizer | 50-65h | 6-8 weeks |
| **Phase 3** (Sep-Oct 2026) | Simulation harness, paper draft start, figures | 40-55h | 5-7 weeks |
| **Phase 4** (Nov-Dec 2026) | Paper finalization, peer review prep, arXiv submission | 30-40h | 4-5 weeks |
| **Phase 5** (Jan 2027) | OSS v1.0 release, Zenodo dataset DOI | 20-25h | 3 weeks |
| **TOTAL** | All components | **204-271h** | **27-34 weeks** |

**Honest reading**: PRD §1.6 says ~18 weeks but that assumes parallel/efficient work. With 8h/week realistic budget and component-level estimates, more honest estimate is **27-34 weeks** to OSS v1.0.

**Implication**: arXiv preprint December 2026 still feasible if Phases 1-3 stay on track. OSS v1.0 January 2027 → realistic. Pap er acceptance Q2 2027 → realistic.

---

## Decision matrix: keep / adapt / rewrite

| Hackathon component | Decision | Rationale |
|---|---|---|
| LightGBM ranker | Keep as **baseline** for paper comparison | Becomes Vereš et al. 2025-style baseline |
| Isotonic calibration | Keep as **baseline** | Same |
| Opus 4.7 LLM expert review | **Drop from v1** | Not in 35 docs; ADR-001 explicit; can be future work in paper §6 |
| DISSENT mechanism | **Drop from v1** | Same as above |
| Live MPC polling | **Drop, replace with batch** | ADR-006 explicit batch/offline for v1 |
| PostgreSQL | **Replace with Parquet** | ADR-002 |
| FastAPI backend | **Replace with pip package** | PRD §5.1 Python API primary |
| React frontend | **Drop entirely** | PRD §1.5 out of scope v1 |
| Three.js visualizations | **Drop entirely** | Same |
| Cross-validation Sentry/Aegis/CAD | **Adapt as ingestion** | Reuse API clients, change runtime to batch |
| Imminent Impactors Library | **Keep as supplementary dataset** | Becomes Zenodo release |
| pytest suite | **Reuse + expand** | Framework stays |
| MIT LICENSE | **Keep** | Already correct (ADR-007) |
| README.md | **Rewrite from scratch** | New repo, new audience, new framing |
| CHANGELOG.md | **Restart at v0.1.0** | New project version line |

---

## Critical gates (re-stated)

### Gate 0 (this week): Reality check
- [ ] Vereš et al. 2025 supplementary data accessible
- [ ] `numpyro` + JAX install successful with GPU
- [ ] MPC NEOCP historical archive reachable (HTML or bulk)
- [ ] NEOMOD3 reachable (email Nesvorný team if needed)

**If any NO** → revisit plan, possibly defer or scope-cut before any further work.

### Gate 1 (June 2026): Phase 1 complete
- All 11 ingestion connectors working
- Parquet lakehouse populated, ~35 GB
- Sky coverage HEALPix maps generated
- Cross-survey context features computed for ≥10K NEOCP candidates
- All Phase 1 tests passing

**If 3× over budget** → drop space weather component (R-12 mitigation per TDD §11)

### Gate 2 (August 2026): Phase 2 complete
- numpyro classifier trains successfully
- Beats `digest2` baseline on non-NEO rejection (statistically significant)
- Beats Vereš et al. 2025 ML models or matches
- ILP optimizer produces rankings for LCO network in <60s
- Calibration ECE < 0.05

**If model doesn't converge after 3 architectural attempts** → fall back to boosted trees + post-hoc calibration. Paper less novel but ships.

### Gate 3 (October 2026): Paper draft
- 80% draft complete
- All MVP success criteria from PRD §4.1 met or near-met
- Domain expert engagement attempted (1 reviewer minimum)

**If no domain expert engagement** → ship arXiv preprint solo, peer review post-submission

### Gate 4 (December 2026): arXiv submission
- All 4 MVP criteria definitively met
- Paper proofread, figures final, bibliography complete
- Repository public with `v0.9.0-preprint` tag
- Zenodo dataset registered with DOI

---

## What this means for next 4 weeks

| Week | Hours | Focus |
|---|---|---|
| W1 (Apr 27 - May 3) | 8h | Phase 0 reality check + repo skeleton + first connector (JPL SBDB) |
| W2 (May 4 - May 10) | 8h | Connectors: MPCORB + NEOCP history |
| W3 (May 11 - May 17) | 8h | Connectors: JPL CAD + Scout + Fireball |
| W4 (May 18 - May 24) | 8h | Storage layer (Parquet lakehouse) + schema registry |

After W4 we re-evaluate based on actual progress vs estimates.

---

## Change log

| Version | Date | Changes |
|---|---|---|
| 1.0 | 2026-04-27 | Initial gap analysis post-hackathon |
