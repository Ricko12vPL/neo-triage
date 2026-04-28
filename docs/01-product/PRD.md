# Product Requirements Document: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Reviewers** | TBD (planetary defense community) |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |
| **Version** | 1.0 |
| **Ticket / Epic** | N/A (research project) |

---

## 1. Overview

### 1.1 Problem Statement

The Vera C. Rubin Observatory begins Legacy Survey of Space and Time (LSST) operations in 2026. Simulations by Wagg et al. (2024) predict that Rubin will add ~129 candidates to the Minor Planet Center's Near-Earth Object Confirmation Page (NEOCP) per night — an 8× increase over current rates — with only ~8.3% purity (genuine NEOs).

The global follow-up telescope network, which confirms or rejects these candidates via secondary observations:

- Currently handles ~27 candidates/night with ~55% purity
- Has not scaled capacity 8× and cannot do so on LSST's timeline
- Relies on `digest2` (a single-score heuristic from 1999, updated 2019) for prioritization
- Leaves ~600 candidates unconfirmed per year due to insufficient follow-up (Vereš et al. 2025)

Under LSST load, this ratio will deteriorate dramatically. Without improvement, follow-up networks will spend the majority of their observing time confirming non-NEO contaminants (primarily faint undiscovered main-belt asteroids), while genuinely hazardous objects risk slipping through unconfirmed.

### 1.2 Target Users

| User Segment | Size | Need | Current Workaround |
|--------------|------|------|-------------------|
| **Professional follow-up observers** (LCO, ESA NEOCC, CSS, LOT) | ~10 networks | Real-time ranked target lists | `digest2` + Scout + manual curation |
| **Amateur follow-up observers** (MPC-registered) | ~200 sites | Which objects to observe tonight | NEOCP page, manual judgment |
| **NASA PDCO / CNEOS** | 1 program office | Insight into follow-up efficiency | Internal analysis |
| **Planetary defense researchers** | ~200 people globally | Reproducible data + methods | Ad hoc per-paper data pipelines |
| **Science journalists / policy makers** | ~dozens | Intuitive NEO risk framing | Talking to CNEOS |

**Primary user:** Professional and advanced amateur follow-up observers making nightly target selection decisions.

### 1.3 Goals (What We WILL Do)

1. Build a Bayesian classifier that estimates P(NEO | observations, context) for every NEOCP candidate with calibrated uncertainty.
2. Integrate cross-survey context features: sky coverage history, non-detections, MBA population priors.
3. Build a follow-up optimization framework that produces per-telescope ranked target lists.
4. Run realistic simulations of LSST-era nights to quantify efficiency gains vs `digest2` baseline.
5. Publish a peer-reviewed paper (arXiv → PSJ or A&A).
6. Release an open-source Python package (`neo-triage`) with documentation.
7. Produce a reference dataset (cross-matched NEOCP + survey coverage + space weather) in Parquet format.

### 1.4 Non-Goals (What We WILL NOT Do)

Explicit non-goals, per FAANG discipline:

1. **We will NOT build a production 24/7 service.** This is research software. Operational deployment is a downstream decision for adopters.
2. **We will NOT compete with Scout or digest2** at their own problem. Scout computes impact probabilities; digest2 scores orbital fits. We prioritize follow-up *given* these signals.
3. **We will NOT do orbit determination** from scratch. We consume orbits computed by JPL, MPC, and existing software (OpenOrb/Find_Orb).
4. **We will NOT observe the sky ourselves.** We are a decision-support system, not a telescope operator.
5. **We will NOT replace human judgment.** Output is a ranked list with uncertainty; final observation decisions rest with observers.
6. **We will NOT handle non-NEO small body science** (comets, TNOs, main belt science) except insofar as MBAs are contaminants.
7. **We will NOT include space-based IR surveys (NEO Surveyor) in v1** — it launches after our publication timeline. v2 work.

### 1.5 Out of Scope for v1 (May Revisit in v2)

- Real-time integration with MPC data feeds
- User-facing web dashboard for observers
- Multi-language client libraries
- Support for amateur-submitted observations as inputs (we consume MPC-disseminated data)

---

## 2. Requirements

### 2.1 Functional Requirements

Requirements use RFC 2119 keywords: **MUST**, **SHOULD**, **MAY**.

#### FR-1: NEOCP Candidate Ingestion
- **FR-1.1** System MUST ingest historical NEOCP candidate data from MPC archives (2019–2026).
- **FR-1.2** System MUST parse `digest2` scores across all 30 categories.
- **FR-1.3** System MUST record final disposition (NEO, MBA, comet, unconfirmed, artifact) for each candidate.
- **FR-1.4** System SHOULD ingest candidate data with ≤ 24h lag for simulation realism.

#### FR-2: Auxiliary Data Ingestion
- **FR-2.1** System MUST ingest MPC MPCORB orbital catalog.
- **FR-2.2** System MUST ingest JPL SBDB physical parameters for all known NEOs.
- **FR-2.3** System MUST ingest NEOWISE diameter and albedo catalog.
- **FR-2.4** System MUST ingest CNEOS fireball database.
- **FR-2.5** System MUST ingest NASA DONKI space weather events (CME, FLR, GST, IPS, SEP).
- **FR-2.6** System MUST ingest MPC pointing data where available.
- **FR-2.7** System SHOULD ingest observatory codes and capability metadata.

#### FR-3: Bayesian Classifier
- **FR-3.1** System MUST compute P(NEO | all_data) for any NEOCP candidate.
- **FR-3.2** System MUST provide posterior uncertainty estimates (credible intervals).
- **FR-3.3** Classifier MUST incorporate at minimum the following feature families:
  - (a) Tracklet features (digest2 scores, magnitude, rate of motion, curvature)
  - (b) Sky position features (ecliptic/galactic latitude, solar elongation)
  - (c) Cross-survey context features (coverage history, non-detections)
  - (d) Environmental features (lunation, space weather indices)
- **FR-3.4** Classifier MUST support ablation mode to isolate contribution of each feature family.
- **FR-3.5** Classifier SHOULD produce calibrated probabilities (expected calibration error < 0.05).

#### FR-4: Follow-up Optimization
- **FR-4.1** System MUST compute per-candidate, per-telescope follow-up value V(c, t, time).
- **FR-4.2** System MUST produce ranked follow-up target lists for configurable telescope networks.
- **FR-4.3** System MUST solve the global allocation problem (assign candidates to telescopes) under network-level capacity constraints.
- **FR-4.4** Optimizer MUST respect observability constraints (airmass, elongation, magnitude).
- **FR-4.5** System SHOULD produce rankings in ≤ 60s for a network of 50 telescopes and 500 candidates.

#### FR-5: Simulation Harness
- **FR-5.1** System MUST simulate historical nights (replay 2024 NEOCP data) for validation.
- **FR-5.2** System MUST simulate LSST-era nights using Rubin-shaped candidate streams.
- **FR-5.3** Simulator MUST model observation outcomes (detection probability as function of magnitude, conditions).
- **FR-5.4** Simulator MUST compute end-of-night metrics (NEO confirmation rate, efficiency, missed hazards).

#### FR-6: Publication Artifacts
- **FR-6.1** System MUST produce publication-quality figures for the paper.
- **FR-6.2** System MUST export the processed, cross-matched dataset in Parquet format.
- **FR-6.3** System MUST provide reproducibility artifacts (seeds, hyperparameters, data checksums).

### 2.2 Non-Functional Requirements

#### NFR-1: Reproducibility
- **NFR-1.1** All experiments MUST be reproducible with a documented seed.
- **NFR-1.2** Data ingestion MUST record source URLs, timestamps, and checksums.
- **NFR-1.3** Model training MUST record all hyperparameters in version control.
- **NFR-1.4** System MUST provide a Docker image reproducing the experimental environment.

#### NFR-2: Performance
- **NFR-2.1** Classifier inference MUST complete in ≤ 100ms per candidate (batch or online).
- **NFR-2.2** Full historical data ingestion MUST complete in ≤ 24h on a 16-core workstation.
- **NFR-2.3** Nightly simulation MUST complete in ≤ 5 minutes for one simulated night.

#### NFR-3: Data Quality
- **NFR-3.1** Cross-matched catalogs MUST have < 0.1% spurious matches (validated against JPL SBDB as ground truth).
- **NFR-3.2** Sky coverage reconstructions MUST agree with published survey metadata to within 5% per night.
- **NFR-3.3** All derived datasets MUST pass schema validation before release.

#### NFR-4: Code Quality
- **NFR-4.1** Python code MUST pass `ruff` linting with the project's ruleset.
- **NFR-4.2** Public API MUST have docstrings (Google-style).
- **NFR-4.3** Critical modules MUST have ≥ 80% unit test coverage.
- **NFR-4.4** Pipeline modules MUST have integration tests against fixture data.

#### NFR-5: Documentation
- **NFR-5.1** Every module MUST have a module-level docstring explaining purpose.
- **NFR-5.2** Public API MUST have user-facing documentation.
- **NFR-5.3** Design decisions MUST be recorded as RFCs (see [11-governance/RFC_TEMPLATE.md](../11-governance/RFC_TEMPLATE.md)).

#### NFR-6: Open Science Compliance
- **NFR-6.1** All code MUST be released under MIT or equivalent permissive license.
- **NFR-6.2** All derived data MUST be released under CC-BY-4.0 or equivalent.
- **NFR-6.3** Paper MUST be submitted to arXiv before (or concurrent with) journal submission.
- **NFR-6.4** Methods MUST be fully described — no proprietary or obfuscated components.

---

## 3. User Stories

### US-1: Follow-up observer on a clear night
> As a **follow-up observer at LCO**, when I log in at dusk, I want to see a **ranked list of the top 20 NEO candidates** I should observe tonight given my telescope's capabilities, so I can **maximize the number of confirmed NEOs per hour of telescope time**.

**Acceptance:**
- Ranked list is sorted by our V(c, t, time) metric
- Each entry shows: designation, P(NEO) with uncertainty, apparent magnitude, observability window, rationale string
- Re-ranking within a single session accounts for recent observations

### US-2: NASA PDCO analyst
> As a **PDCO program analyst**, I want to **backtest how follow-up prioritization would have changed outcomes for historical NEOCP candidates**, so I can **quantify the value of adopting a cross-survey-aware prioritization system**.

**Acceptance:**
- Historical replay mode runs 2019–2024 data
- Outputs: NEOs confirmed earlier, NEOs that would have been missed, resource savings
- Case-study output for specific events (e.g., 2024 YR4)

### US-3: Amateur observer
> As an **amateur observer with a 0.4m telescope in the northern hemisphere**, I want to see **which candidates are accessible to my equipment and benefit most from my contribution**, so I can **contribute usefully without duplicating professional coverage**.

**Acceptance:**
- Rankings parameterized by telescope aperture, site coordinates
- Rankings de-prioritize candidates already being observed by larger facilities
- Simple CLI/notebook interface

### US-4: Peer reviewer
> As a **peer reviewer for PSJ**, I want to **reproduce the paper's headline results** end-to-end from public data, so I can **verify the claims**.

**Acceptance:**
- `make reproduce` runs full pipeline on public data
- Produces the paper's Table 1 and Figure 3 within tolerance
- Runtime under 48h on commodity hardware

### US-5: Planetary defense researcher
> As a **researcher studying LSST-era NEO discovery**, I want to **use the cross-matched dataset as input to my own research**, so I can **avoid duplicating six months of data engineering**.

**Acceptance:**
- Parquet dataset is self-contained with documented schema
- Includes: NEOCP candidates with dispositions, sky coverage maps, space weather indices
- Versioned release on Zenodo or equivalent

---

## 4. Success Criteria

### 4.1 Minimum Viable Paper (MVP)

The paper is publishable if ALL of the following hold:

- [ ] **M-1:** Cross-survey context features measurably improve NEO/non-NEO classification over `digest2` alone (statistically significant, p < 0.01)
- [ ] **M-2:** Follow-up optimization reduces non-NEO observation time by > 50% in simulation (vs baseline of random sampling from `digest2` > 65)
- [ ] **M-3:** Forecasting model provides actionable predictions for LSST Year 1 follow-up demand with explicit uncertainty
- [ ] **M-4:** Hazardous NEO (PHA) recall ≥ 99% on held-out test set
- [ ] **M-5:** All methods reproducible end-to-end from public data

### 4.2 Full Success

MVP criteria plus:

- [ ] **F-1:** Bayesian model outperforms Vereš et al. (2025) ML baseline on non-NEO rejection (> 85% vs their 80%)
- [ ] **F-2:** Space weather effect is either quantified (effect size with 95% CI) or ruled out (upper bound with statistical power)
- [ ] **F-3:** Open-source package is documented and installable via `pip`
- [ ] **F-4:** Paper accepted at PSJ or A&A after peer review
- [ ] **F-5:** Dataset release on Zenodo with DOI
- [ ] **F-6:** ≥ 1 external follow-up observer provides feedback on the tool

### 4.3 Stretch Goals

- [ ] **S-1:** Real-time integration with MPC/NEOCP data feeds
- [ ] **S-2:** Adopted by at least one follow-up network for internal use (LCO, ESA NEOCC, or CSS)
- [ ] **S-3:** Invited talk at DPS, Planetary Defense Conference, or similar

### 4.4 How We Measure

| Criterion | Metric | Measurement Method |
|-----------|--------|-------------------|
| M-1 | AUC lift over `digest2` | Held-out test set (2024+) ROC analysis |
| M-2 | Non-NEO hours / total hours | End-of-night simulation metrics |
| M-3 | Year-1 prediction with 90% CI | Bootstrap over posterior samples |
| M-4 | PHA recall at decision threshold | Held-out PHA subset |
| F-1 | Non-NEO rejection rate at 95% NEO recall | Same protocol as Vereš et al. 2025 |

---

## 5. User Experience

### 5.1 Interfaces

Three surface areas:

1. **Python API** (primary) — for researchers, integrators
   ```python
   from neo_triage import Classifier, Optimizer
   
   clf = Classifier.from_pretrained("v1.0")
   posteriors = clf.predict(candidates)
   
   opt = Optimizer(network=lco_network)
   schedule = opt.allocate(candidates, posteriors, night=tonight)
   ```

2. **CLI** — for operators, quick ad-hoc use
   ```
   neo-triage rank --network=lco --night=2026-05-12 --output=schedule.csv
   neo-triage simulate --scenario=lsst-y1 --nights=30
   ```

3. **Jupyter notebooks** — for reproducibility of paper figures
   - `notebooks/01-eda.ipynb`
   - `notebooks/02-model-validation.ipynb`
   - `notebooks/03-scenario-forecasts.ipynb`

### 5.2 Out of Scope for v1

- Web dashboard
- Real-time alerts (push notifications)
- Multi-language bindings
- Graphical telescope scheduler

---

## 6. Dependencies

### 6.1 Data Dependencies

| Source | Criticality | Status | Risk |
|--------|-------------|--------|------|
| MPC MPCORB | BLOCKING | Public, stable | Low |
| MPC NEOCP history | BLOCKING | Partially published (Vereš 2025 supplementary) | Medium |
| JPL SBDB APIs | BLOCKING | Public, stable | Low |
| JPL CAD API | HIGH | Public, stable | Low |
| NEOWISE PDS | HIGH | Public, archived | Low |
| CNEOS Fireballs | MEDIUM | Public API | Low |
| NASA DONKI | MEDIUM | Public API (key required) | Low |
| MPC Pointings | OPTIONAL | Limited availability | Handled via fallback |
| NOAA Solar Indices | OPTIONAL | Public archives | Low |

### 6.2 Software Dependencies

See [02-design/TDD.md §6](../02-design/TDD.md#6-technology-choices) for the full stack rationale.

### 6.3 External Human Dependencies

- **None blocking.** The project is an independent research effort.
- **Desired:** Feedback from 1-2 follow-up observers, 1 MPC staff member, 1 CNEOS researcher.

---

## 7. Constraints

### 7.1 Technical Constraints

- Single-person development team (primary author)
- Commodity hardware budget (workstation + occasional cloud burst)
- Public-data-only (no proprietary telescope allocations, no non-public NEOCP internals)

### 7.2 Timeline Constraints

- Rubin/LSST enters full operations during 2026 — the problem is already arriving
- Competing papers possible; fast execution matters
- Target: arXiv submission Q4 2026

### 7.3 Regulatory / Ethical Constraints

- **ITAR/EAR:** NEO data is non-sensitive. No export restrictions apply.
- **Privacy:** No PII handled except observer names in public MPC submissions (which are already public).
- **Open science:** Commitment to full disclosure of methods and data.
- **Dual-use:** Planetary defense is by nature protective, not offensive. No dual-use concerns.

---

## 8. Assumptions

Explicit assumptions, so they can be challenged:

- **A-1:** Vereš et al. (2025) supplementary data is accessible or reproducible.
- **A-2:** Rubin/LSST enters full operations during 2026 (not delayed beyond paper timeline).
- **A-3:** `digest2` remains the MPC's operational NEOCP scoring method through LSST Year 1.
- **A-4:** Published survey metadata (FOV, cadence, limiting mag) is accurate to within 10%.
- **A-5:** NEOMOD3 population model is a reasonable prior for the true NEO population.
- **A-6:** Our definition of "follow-up efficiency" (NEOs confirmed per telescope-hour) is what the community actually wants to maximize. *This should be validated with user research.*

---

## 9. Open Questions

- **Q-1:** Is there a clean API for real-time NEOCP data, or do we need to scrape? (Research task; assumed: historical data for v1.)
- **Q-2:** What level of interest exists at CNEOS / MPC for external prioritization tools? (Solicit feedback post-preprint.)
- **Q-3:** Should we engage the Sorcha team for LSST candidate simulation, or build our own simpler model?
- **Q-4:** Is our cross-survey context approach patentable / publishable as standalone method? (Consulted: no — publishable as paper, not patent.)

---

## 10. Appendix: Glossary Pointer

Unfamiliar terms (NEOCP, digest2, PHA, MOID, etc.): see [99-appendix/GLOSSARY.md](../99-appendix/GLOSSARY.md).

---

## 11. Review & Sign-off

| Reviewer | Role | Status | Date |
|----------|------|--------|------|
| TBD | Scientific reviewer (astronomy) | ⬜ | — |
| TBD | Scientific reviewer (ML) | ⬜ | — |
| TBD | Follow-up observer representative | ⬜ | — |

*This PRD is a living document. Changes after APPROVED status require RFC (see [11-governance/RFC_TEMPLATE.md](../11-governance/RFC_TEMPLATE.md)).*
