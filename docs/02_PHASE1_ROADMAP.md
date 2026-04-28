# Phase 1 Detailed Roadmap (Apr 27 — June 28, 2026)

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-27 |
| **Phase** | 1 of 5 |
| **Budget** | 8h/week × 9 weeks = 72h (matches Gap Analysis estimate of 60-80h) |
| **Goal** | Data foundation: ingestion + storage + cross-survey features |

---

## Phase 1 success criteria

By end of June 2026:

- [ ] All 11 ingestion connectors functional (MPC × 4, JPL × 4, NEOWISE, DONKI, NOAA SWPC)
- [ ] Parquet lakehouse populated with raw + processed data
- [ ] Cross-match engine (NEOCP → MPC final dispositions) working with ≥99% precision on Vereš 2025 known cases
- [ ] Sky coverage HEALPix maps for 2024 calendar year (full year)
- [ ] Cross-survey context features computed for ≥10K NEOCP candidates
- [ ] ≥80% test coverage on critical modules (ingestion, storage, features)
- [ ] CI green: ruff + mypy + pytest passing on every commit
- [ ] MkDocs site live on GitHub Pages

---

## Week-by-week breakdown

### Week 1 (Apr 27 — May 3): Foundation + Phase 0 + first connector

**Hours**: 8h

**Tasks**:

| # | Task | Hours | Deliverable |
|---|---|---|---|
| 1.1 | **Gate 0 reality check** | 2h | Vereš data confirmed accessible OR fallback documented |
| 1.2 | New repo `neo-triage` setup, structure, README, CONTRIBUTING | 1.5h | Repo public on GitHub, structure matches TDD §5 |
| 1.3 | `numpyro` + JAX local install validation | 1h | `python -c "import numpyro; print(numpyro.__version__)"` works |
| 1.4 | First connector: JPL SBDB (proof-of-concept) | 2.5h | `neo_triage.ingestion.jpl.sbdb` connector + tests |
| 1.5 | GitHub Actions CI skeleton | 1h | `.github/workflows/ci.yml` runs on push |

**Exit criteria**: Repo exists, CI passes, JPL SBDB connector ingests bulk SBDB query, Phase 0 gates passed or fallback documented.

**If Gate 0 fails** (Vereš data inaccessible, numpyro install broken):
- Stop Phase 1 work
- Document specific blocker
- Revisit roadmap with R-2/R-4 mitigation activated

---

### Week 2 (May 4 — May 10): MPC ingestion

**Hours**: 8h

**Tasks**:

| # | Task | Hours | Deliverable |
|---|---|---|---|
| 2.1 | Connector base class (`Connector` ABC) | 1.5h | `neo_triage.ingestion.base.Connector` with fetch/parse/validate/store contract |
| 2.2 | MPC MPCORB connector (bulk catalog) | 2h | Parses MPCORB.DAT, ~1.4M MBA records to Parquet |
| 2.3 | MPC NEOCP history connector (Vereš 2025 supplementary) | 2.5h | ~24K labeled tracklets in Parquet with class labels |
| 2.4 | Provenance manifest system | 1h | `_manifest.json` sidecar with SHA-256 + URL + timestamp |
| 2.5 | Tests for connectors | 1h | pytest fixtures + integration tests with sample data |

**Exit criteria**: Both MPC connectors functional, manifest system working, tests passing.

**Risk watch**: MPC NEOCP historical access (R-2). If Vereš 2025 supplementary not parseable, fallback to MPEC archive reconstruction (PRD §6.1 risk plan).

---

### Week 3 (May 11 — May 17): JPL ingestion

**Hours**: 8h

**Tasks**:

| # | Task | Hours | Deliverable |
|---|---|---|---|
| 3.1 | JPL CAD connector | 2h | Close approach data ingested for ~40K NEOs |
| 3.2 | JPL Scout connector | 2h | Real-time hazard scores parser (when scrapable) |
| 3.3 | JPL Fireball connector | 1.5h | Fireball events database (~1K events) |
| 3.4 | JPL SBDB enhancement (full physical params) | 1.5h | Extend Week 1 SBDB connector with NEOWISE-derived diameters |
| 3.5 | Rate limiting framework | 1h | Reusable `RateLimiter` class respecting NASA/MPC limits |

**Exit criteria**: All 4 JPL data sources flowing into Parquet lakehouse with provenance tracking.

---

### Week 4 (May 18 — May 24): Storage layer + schema governance

**Hours**: 8h

**Tasks**:

| # | Task | Hours | Deliverable |
|---|---|---|---|
| 4.1 | Parquet lakehouse layout (raw/processed/features hierarchy) | 1.5h | Filesystem structure per TDD §5.2 |
| 4.2 | Schema registry (Polars/PyArrow schemas in `src/schemas/`) | 2.5h | All 15 tables from DATA_MODEL.md §1.1 schema-defined |
| 4.3 | Schema validation framework | 1.5h | `validate(df, schema)` runs on every read/write |
| 4.4 | Versioning conventions enforcement | 1.5h | `v=YYYY-MM-DD` enforced on raw data writes |
| 4.5 | Storage layer tests | 1h | Property-based tests via `hypothesis` for schema invariants |

**Exit criteria**: Storage layer documented + tested + schema-validated. All Week 1-3 connectors write through storage layer.

---

### Week 5 (May 25 — May 31): Auxiliary data sources

**Hours**: 8h

**Tasks**:

| # | Task | Hours | Deliverable |
|---|---|---|---|
| 5.1 | NEOWISE PDS connector (IR diameters + albedos) | 2.5h | ~164K records ingested |
| 5.2 | NASA DONKI connector (space weather events) | 2h | CME, FLR, GST, IPS, SEP events ingested |
| 5.3 | NOAA SWPC connector (solar indices) | 2h | F10.7 + Kp index time series |
| 5.4 | MPC observations connector (obs80 format) | 1.5h | Stream of historical observations parser |

**Exit criteria**: 11 of 11 ingestion connectors functional. Full data inventory available locally.

---

### Week 6 (Jun 1 — Jun 7): Cross-match engine

**Hours**: 8h

**Tasks**:

| # | Task | Hours | Deliverable |
|---|---|---|---|
| 6.1 | Cross-match algorithm (NEOCP trksub → MPC designation) | 3h | `crossmatch_neocp_to_mpc()` per TDD §5.3.1 |
| 6.2 | Tolerance configuration (5 arcsec, 60 sec per MPC conventions) | 1h | Configurable via Pydantic config |
| 6.3 | Validation: 100 known cases manual spot-check | 2h | Documented in `notebooks/00-crossmatch-validation.ipynb` |
| 6.4 | Regression test suite | 2h | Automated tests with fixture data |

**Exit criteria**: Cross-match engine works with ≥99% precision on known cases. Documented limitations on unknown cases.

---

### Week 7 (Jun 8 — Jun 14): Sky coverage HEALPix

**Hours**: 8h

**Tasks**:

| # | Task | Hours | Deliverable |
|---|---|---|---|
| 7.1 | HEALPix grid setup (NSIDE=64, ~1 deg² pixels) | 1.5h | `src/features/sky_coverage.py` infrastructure |
| 7.2 | MPC pointings parser (where available) | 2h | Per-night pointing records loaded |
| 7.3 | FOV rasterization onto HEALPix grid | 2.5h | Per-night per-survey limiting magnitude maps |
| 7.4 | Fallback: approximate coverage from survey patterns | 2h | ATLAS / Pan-STARRS / CSS approximations per TDD §5.3.2 |

**Exit criteria**: Sky coverage maps for 2024 full year generated. Validated against known object recoveries.

**Risk watch**: R-3 (MPC pointings sparse). Fallback already in scope.

---

### Week 8 (Jun 15 — Jun 21): Cross-survey context features

**Hours**: 8h

**Tasks**:

| # | Task | Hours | Deliverable |
|---|---|---|---|
| 8.1 | Feature: hours_since_X_coverage per survey | 1.5h | F-X-1 family per MODEL_CARD §2.1 |
| 8.2 | Feature: limiting magnitude in recent coverage | 1.5h | F-X-2 family |
| 8.3 | Feature: nondetection_prob_if_mba (NOVEL) | 3h | F-X-3 — uses expected magnitude per class |
| 8.4 | Feature: expected_mba_density from MPCORB | 1h | F-X-4 |
| 8.5 | Feature store materialization (lazy + cached) | 1h | `src/features/store.py` |

**Exit criteria**: Cross-survey context features computed for ≥10K NEOCP candidates. **This is the NOVEL contribution.**

---

### Week 9 (Jun 22 — Jun 28): Phase 1 wrap + documentation

**Hours**: 8h

**Tasks**:

| # | Task | Hours | Deliverable |
|---|---|---|---|
| 9.1 | Test coverage audit + gaps filled to ≥80% | 2h | `pytest --cov` report meets target |
| 9.2 | MkDocs setup + initial site | 1.5h | GitHub Pages live with all 35 docs rendered |
| 9.3 | Phase 1 retrospective document | 1h | What worked, what didn't, scope changes for Phase 2 |
| 9.4 | Update CHANGELOG.md | 0.5h | v0.1.0-phase1 tagged |
| 9.5 | Phase 1 reviewer outreach (1-2 domain experts) | 2h | Email drafted + sent inviting review of foundations |
| 9.6 | Phase 2 detailed planning | 1h | Roadmap document for Jul-Aug 2026 work |

**Exit criteria**: Phase 1 wrapped, repository in clean state, documentation site live, Phase 2 ready to start.

---

## Daily/weekly cadence

**Suggested rhythm** (8h/week, flexible):

- **Mon-Fri evenings**: 1h/day quick tasks (small commits, tests, docs)
- **Saturday morning**: 3-4h focus block (large coding tasks)
- **Sunday**: Reserved for life / X_Quant / thesis. NO neo-triage by default.

**Buffer**: Weeks have 1-2h slack for unexpected issues. If a week runs >9h, treat as warning sign for scope-cut.

**Commit discipline**:
- Every commit passes CI before push
- Conventional commits format (`feat:`, `fix:`, `docs:`, `test:`, `chore:`)
- Atomic commits, one logical change per commit
- Commit messages reference TDD/PRD/Model Card sections

---

## Reality check protocol

**Every Sunday evening (15 min)**:

1. Review week: hours actually spent vs 8h budget
2. Check progress vs week's exit criteria — green/yellow/red
3. If yellow: identify blocker, plan adjustment
4. If red 2 weeks running: invoke scope-cut from `04_REALITY_CHECK_PROTOCOL.md`
5. Update `06_PROJECT_JOURNAL.md` with notes

**Every month (end-of-month, 1h)**:

1. Review month's progress vs phase milestone
2. Risk register review (TDD §11.1)
3. External landscape check: any competing arXiv papers? (R-1 watch)
4. Adjust next month's plan if needed

---

## Phase 1 risk register (active risks)

| Risk | Likelihood | Impact | Mitigation | Watch trigger |
|---|---|---|---|---|
| R-2: NEOCP historical data limited | Medium | High | Vereš 2025 supplementary primary; MPEC fallback | Week 2, no parser working |
| R-3: MPC pointings sparse | Medium | High | Fallback approximate coverage | Week 7, <50% coverage |
| R-4: Training data insufficient | Medium | Medium | Start simpler, add hierarchy incrementally | Week 8, <5K usable candidates |
| R-12: Author burnout / timeline slip | Medium | Medium | 8h/week firm cap; Sunday off rule | Any week >12h |
| R-13 (NEW): Domain expert non-responsive | Medium | Low | Solo arXiv preprint as fallback | Week 9, no replies |

---

## Tools needed (Week 1 acquire)

- [ ] GitHub repo: `Ricko12vPL/neo-triage` (public, MIT)
- [ ] GitHub Actions: configured + tested
- [ ] GitHub Pages: enabled for `gh-pages` branch (MkDocs)
- [ ] Local dev: Python 3.12, `uv`, JAX with GPU/CPU
- [ ] Editor: VS Code with Pylance, ruff extension
- [ ] Optional: Codecov.io for coverage reports

---

## What's NOT in Phase 1

Explicit non-scope to prevent creep:

- ❌ Bayesian classifier training (Phase 2)
- ❌ ILP optimizer (Phase 2)
- ❌ Simulation harness (Phase 3)
- ❌ Paper writing (Phase 3-4)
- ❌ Web frontend (out of v1 entirely)
- ❌ Real-time MPC integration (out of v1)
- ❌ LLM expert reasoning (architectural decision: not in 35 docs)

---

## Change log

| Version | Date | Changes |
|---|---|---|
| 1.0 | 2026-04-27 | Initial Phase 1 detailed roadmap |
