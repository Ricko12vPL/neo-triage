# Technical Design Document: neo-triage

| | |
|---|---|
| **Title** | Bayesian Prioritization Framework for NEO Follow-up Observations |
| **Author** | Kacper Saks |
| **Reviewers** | TBD |
| **Approvers** | TBD |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |
| **Version** | 1.0 |
| **Related Docs** | [PRD](../01-product/PRD.md), [Architecture](../03-architecture/SYSTEM_ARCHITECTURE.md), [Data Model](../04-data/DATA_MODEL.md), [Model Card](../05-ml/MODEL_CARD.md) |

---

## Abstract

This document specifies the technical design of `neo-triage`, a Bayesian prioritization framework for Near-Earth Object follow-up observations in the Rubin/LSST era. The system ingests NEOCP candidate streams, enriches them with cross-survey observational context and space weather data, applies a hierarchical Bayesian classifier to produce calibrated P(NEO) posteriors, and optimizes the allocation of follow-up telescope time across a globally distributed network. This TDD is the canonical design artifact for the project and supersedes any conflicting descriptions in earlier documents.

---

## Table of Contents

1. [Context & Motivation](#1-context--motivation)
2. [Domain Model](#2-domain-model)
3. [Goals & Non-Goals](#3-goals--non-goals)
4. [High-Level Design](#4-high-level-design)
5. [Detailed Design](#5-detailed-design)
6. [Technology Choices](#6-technology-choices)
7. [Alternatives Considered](#7-alternatives-considered)
8. [Trade-offs](#8-trade-offs)
9. [Testing & Validation](#9-testing--validation)
10. [Rollout & Deployment](#10-rollout--deployment)
11. [Risks](#11-risks)
12. [Open Questions](#12-open-questions)
13. [Appendices](#13-appendices)

---

## 1. Context & Motivation

### 1.1 The Problem

Full context: [00-overview/EXECUTIVE_SUMMARY.md](../00-overview/EXECUTIVE_SUMMARY.md). Condensed here:

The Vera C. Rubin Observatory's LSST begins operations in 2026 and will generate ~130 NEOCP candidates per night (8× current rate) with only ~8.3% purity. The global follow-up telescope network cannot scale 8× and lacks automated cross-survey-aware prioritization. Without intervention, observing time will be dominated by non-NEO contaminants, and genuine hazardous objects risk going unconfirmed.

### 1.2 Why Now

- Rubin enters full operations during 2026 (first light achieved 2025; ramp-up ongoing)
- Vereš et al. (2025) published improved `digest2` filtering — demonstrates that the problem is being studied but not solved at system level
- Wagg et al. (2024) quantified the LSST-era burden on follow-up — defined the problem
- No existing system integrates cross-survey non-detection information in a principled way
- 2024 YR4 event demonstrated how quickly global follow-up resources can be monopolized

### 1.3 Prior Art

| System | Operator | Strength | Gap for LSST Era |
|--------|----------|----------|------------------|
| `digest2` | MPC | Industry standard scoring | Single-tracklet; no cross-survey; 45% FP rate |
| Scout | CNEOS | Real-time hazard assessment | Impact probability, not FP filtering |
| NEOfixer | CSS | Per-station benefit/cost/urgency | Heuristic ranking; not cross-survey |
| ESA Priority List | ESA NEOCC | Ranked priorities | Heuristic; ESA telescopes focused |
| NEOExchange | LCO | Target management for LCO | Network-specific |
| Vereš et al. 2025 | Literature | ML classifier (80% non-NEO rejection) | Post-hoc; no real-time context |

**Our novelty:** (1) cross-survey context features — using non-detections as information; (2) global (not per-station) optimization; (3) calibrated Bayesian uncertainty throughout.

---

## 2. Domain Model

For readers unfamiliar with the domain. Authoritative glossary: [99-appendix/GLOSSARY.md](../99-appendix/GLOSSARY.md).

### 2.1 The NEO Lifecycle

```mermaid
flowchart LR
    A[Survey observation] --> B{Moving object<br/>detected?}
    B -->|Yes| C[Tracklet submitted<br/>to MPC]
    C --> D[digest2 scoring]
    D -->|Score ≥ 65| E[Posted to NEOCP]
    D -->|Score < 65| Z[Not considered NEO]
    E --> F{Follow-up<br/>observations<br/>within ~5 days}
    F -->|Sufficient| G[Orbit refined]
    F -->|Insufficient| X[Lost / Unconfirmed]
    G --> H{Is it a NEO?}
    H -->|Yes| I[Designated NEO;<br/>Sentry monitoring]
    H -->|No| J[Added to MBA/other catalog]
    I --> K{Hazardous?}
    K -->|Yes| L[PHA;<br/>high-priority tracking]
    K -->|No| M[Regular NEO tracking]
```

### 2.2 Key Entities

- **Tracklet** — a series of observations of a moving object within one night
- **NEOCP candidate** — a tracklet posted to the MPC's NEO Confirmation Page for follow-up
- **`digest2` score** — a 0–100 probability score that the tracklet represents an NEO orbit
- **Follow-up** — additional observations of an NEOCP candidate from other telescopes to extend the observation arc and refine the orbit
- **Orbit determination** — computing Keplerian elements (a, e, i, Ω, ω, M) from observations
- **Disposition** — final classification after sufficient observation: NEO, MBA, comet, artifact, or unconfirmed
- **PHA (Potentially Hazardous Asteroid)** — NEO with MOID < 0.05 AU and H < 22

### 2.3 The Data Flow Landscape

```mermaid
flowchart TB
    subgraph Surveys["Survey Telescopes"]
        CSS[Catalina Sky Survey]
        PS[Pan-STARRS]
        ATLAS[ATLAS]
        RUBIN[Rubin / LSST]
        OTHER[Other surveys]
    end
    
    subgraph MPC["Minor Planet Center"]
        INGEST[Observation ingest]
        DIGEST[digest2 scoring]
        NEOCP[NEOCP]
        MPCORB[MPCORB catalog]
    end
    
    subgraph JPL["JPL / CNEOS"]
        SBDB[Small-Body DB]
        SCOUT[Scout]
        SENTRY[Sentry]
        CAD[Close Approach DB]
    end
    
    subgraph Followup["Follow-up Network"]
        LCO[LCO Network]
        ESA[ESA NEOCC telescopes]
        CSSFU[CSS follow-up]
        AMATEURS[Amateur observers]
    end
    
    Surveys --> INGEST
    INGEST --> DIGEST
    DIGEST --> NEOCP
    NEOCP -.read.-> SCOUT
    INGEST --> MPCORB
    MPCORB -.read.-> SBDB
    SBDB --> SENTRY
    NEOCP --> Followup
    SCOUT -.prioritize.-> Followup
    Followup -.observations.-> INGEST
    
    style NEOCP fill:#ff9999
    style Followup fill:#ffcc99
```

**Where `neo-triage` fits:** Between NEOCP and the follow-up network. We consume everything upstream (NEOCP, Scout, SBDB, CAD, survey metadata) and produce enriched prioritization outputs for follow-up operators.

---

## 3. Goals & Non-Goals

### 3.1 Goals

**G-1:** Build a reproducible research pipeline that ingests all relevant public data for the NEO follow-up decision problem.

**G-2:** Train a Bayesian hierarchical classifier that beats `digest2` and matches-or-beats Vereš et al. (2025) on NEOCP candidate classification.

**G-3:** Build an optimization framework that produces ranked follow-up targets for configurable telescope networks.

**G-4:** Quantify, via realistic simulation, the efficiency gain of our approach under LSST-era load.

**G-5:** Publish the work as a peer-reviewed paper and an open-source package.

### 3.2 Non-Goals

See also [PRD §1.4](../01-product/PRD.md#14-non-goals-what-we-will-not-do).

- **NG-1:** 24/7 production service. This is a research prototype. Adoption paths are a secondary goal.
- **NG-2:** Replacing `digest2`, Scout, or Sentry. We augment, we don't replace.
- **NG-3:** Custom orbit determination. We consume JPL-computed orbits.
- **NG-4:** Impact probability calculations. That's Sentry's job; we consume its output.
- **NG-5:** Handling non-NEO science (comets, main-belt asteroids as targets).

### 3.3 Success Criteria

See [PRD §4](../01-product/PRD.md#4-success-criteria) for quantitative success metrics.

---

## 4. High-Level Design

### 4.1 System Architecture (Conceptual)

```mermaid
flowchart TB
    subgraph EXT["External Data Sources"]
        A1[MPC APIs & Archives]
        A2[JPL SBDB / CAD / Scout]
        A3[NEOWISE PDS]
        A4[CNEOS Fireballs]
        A5[NASA DONKI]
        A6[NOAA Solar Indices]
    end
    
    subgraph INGEST["Layer 1: Ingestion"]
        B1[Connectors]
        B2[Validators]
        B3[Deduplicators]
    end
    
    subgraph STORE["Layer 2: Storage"]
        C1[(Parquet Lakehouse)]
        C2[Schema Registry]
    end
    
    subgraph FEATURE["Layer 3: Feature Engineering"]
        D1[Cross-match engine]
        D2[Sky coverage HEALPix]
        D3[Feature store]
    end
    
    subgraph MODEL["Layer 4: Bayesian Classifier"]
        E1[Prior module]
        E2[Likelihood module]
        E3[Posterior inference]
    end
    
    subgraph OPT["Layer 5: Optimization"]
        F1[Value-of-information]
        F2[ILP solver]
        F3[Schedule generator]
    end
    
    subgraph SIM["Layer 6: Simulation"]
        G1[Candidate generator]
        G2[Observation sim]
        G3[Metrics engine]
    end
    
    subgraph OUT["Layer 7: Outputs"]
        H1[CLI / API]
        H2[Paper figures]
        H3[OSS package]
        H4[Dataset release]
    end
    
    EXT --> INGEST
    INGEST --> STORE
    STORE --> FEATURE
    FEATURE --> MODEL
    FEATURE --> OPT
    MODEL --> OPT
    MODEL --> SIM
    OPT --> SIM
    SIM --> OUT
    MODEL --> OUT
    OPT --> OUT
```

### 4.2 Design Principles

1. **Reproducibility first.** Every computation has a deterministic input specification (data version + code version + seed).
2. **Layered separation.** Ingestion, storage, features, modeling, optimization, simulation are independent layers with explicit contracts.
3. **Offline-first.** v1 is batch/offline. Real-time integration is a v2 concern.
4. **Calibrated uncertainty everywhere.** Every probability output includes a credible interval. No point estimates without error bars.
5. **Fail loud.** Schema violations, missing data, model drift should fail loudly, not silently degrade.
6. **Instrument everything.** Counters, timings, quality metrics on every stage for debugging and paper reporting.

### 4.3 Component Summary

| # | Component | Responsibility | Detail |
|---|-----------|---------------|--------|
| 1 | Ingestion | Pull external data; validate; normalize | [§5.1](#51-ingestion-layer) |
| 2 | Storage | Parquet lakehouse with schema governance | [§5.2](#52-storage-layer) |
| 3 | Feature Engineering | Cross-match; sky coverage; features | [§5.3](#53-feature-engineering-layer) |
| 4 | Bayesian Classifier | Hierarchical model; MCMC/VI | [§5.4](#54-bayesian-classifier) |
| 5 | Optimizer | VOI scoring; ILP allocation | [§5.5](#55-optimizer) |
| 6 | Simulator | Replay + LSST scenarios; metrics | [§5.6](#56-simulator) |
| 7 | Delivery | CLI, Python API, paper artifacts | [§5.7](#57-delivery-layer) |

---

## 5. Detailed Design

### 5.1 Ingestion Layer

**Responsibility:** Pull external data into local storage with validated schema, track provenance.

**Inputs:** External HTTPS APIs, FTP archives, published supplementary data.

**Outputs:** Raw Parquet files in `data/raw/` with sidecar metadata.

**Architecture:**

```
src/ingestion/
├── base.py              # Abstract Connector class
├── mpc/
│   ├── mpcorb.py        # Bulk MPCORB ingester
│   ├── neocp_history.py # Historical NEOCP candidates
│   └── observations.py  # obs80-format parser
├── jpl/
│   ├── sbdb_query.py    # Bulk SBDB query
│   ├── cad.py           # Close-approach data
│   ├── scout.py         # Real-time hazard data
│   └── fireball.py      # Fireball events
├── neowise/
│   └── pds_diameters.py # NEOWISE PDS archive
├── nasa/
│   └── donki.py         # Space weather events
├── noaa/
│   └── swpc.py          # Solar indices
└── registry.py          # Source catalog + checksums
```

**Connector contract:**

```python
class Connector(ABC):
    """Base class for all data ingestion connectors."""
    
    source_name: str
    source_url: str
    update_frequency: Frequency  # MANUAL, DAILY, MONTHLY, ONCE
    
    @abstractmethod
    def fetch(self, since: datetime | None = None) -> bytes:
        """Retrieve raw bytes from the source."""
    
    @abstractmethod
    def parse(self, raw: bytes) -> pl.DataFrame:
        """Parse raw bytes into a normalized DataFrame."""
    
    @abstractmethod
    def validate(self, df: pl.DataFrame) -> ValidationReport:
        """Run schema + semantic validation."""
    
    def ingest(self, since: datetime | None = None) -> IngestionResult:
        """Full pipeline: fetch → parse → validate → store."""
        raw = self.fetch(since)
        df = self.parse(raw)
        report = self.validate(df)
        if not report.passed:
            raise IngestionError(report)
        path = self.store(df)
        self.record_provenance(path, raw, df, report)
        return IngestionResult(path=path, report=report)
```

**Error handling:**

- Transient errors (network, 5xx) → exponential backoff, max 5 retries
- Persistent errors → fail loudly, log to incident channel
- Schema violations → fail; do not store; alert
- Partial data → store with quality flag; alert

**Rate limiting:**

- NASA API: 1000 req/hr (with API key) — well within our needs for bulk operations
- MPC: respect robots.txt, throttle to 1 req/sec for non-bulk endpoints
- JPL SBDB: bulk query supports ~50k objects per call; split cleanly

**Provenance:**

Every ingested dataset records in `data/raw/_manifest/`:
- Source URL and retrieval timestamp
- SHA-256 checksum of raw bytes
- Record count
- Schema version
- Ingestion code git commit

### 5.2 Storage Layer

**Responsibility:** Durable, versioned, queryable storage of raw and derived data.

**Design:** Parquet lakehouse pattern on local filesystem, structured as:

```
data/
├── raw/                        # Raw ingested data (immutable)
│   ├── mpc_mpcorb/
│   │   ├── v=2026-04-15/       # Versioned by retrieval date
│   │   │   ├── mpcorb.parquet
│   │   │   └── _manifest.json
│   │   └── v=2026-04-16/
│   ├── jpl_sbdb_neos/
│   └── ...
├── processed/                  # Derived / cross-matched
│   ├── neocp_labeled/
│   │   └── v=2026-04-16/
│   └── sky_coverage/
│       └── v=2026-04-16/
└── features/                   # Feature store
    └── v=2026-04-16/
```

**Schema governance:**

- All schemas defined in `src/schemas/` as Polars/PyArrow schemas
- Schema version numbers; breaking changes require RFC
- Validation runs on every read and write

**Versioning:**

- Raw data: versioned by retrieval date (`v=YYYY-MM-DD`)
- Derived data: versioned by processing date + input data versions
- No in-place mutation: all updates produce new versions
- Old versions retained until explicit cleanup (research reproducibility)

**Concurrency:**

- Single-writer assumption (one process at a time for writes)
- Readers can be concurrent
- Write operations: write to temp path, then rename (atomic on local FS)

**Scale:**

- Expected max: ~35 GB across all datasets
- Partitioning strategy: by year for observations, by orbit class for catalogs, HEALPix for sky data
- Compression: zstd level 3 (balances speed and size)

### 5.3 Feature Engineering Layer

**Responsibility:** Transform raw observations into features consumable by the classifier and optimizer.

**Key sub-modules:**

#### 5.3.1 Cross-match Engine

Matches NEOCP candidates to their eventual MPC-assigned designations (post-confirmation) to produce training labels.

```python
def crossmatch_neocp_to_mpc(
    neocp: pl.DataFrame,
    mpcorb: pl.DataFrame,
    tolerance: Tolerance,
) -> pl.DataFrame:
    """
    Match each NEOCP tracklet to the final designated object, if confirmed.
    
    Uses trksub, submit date, and first observation time as match keys;
    falls back to positional matching within tolerance.
    """
```

Tolerance: 5 arcsec positional, 60 seconds temporal, per MPC conventions.

**Validation:** Manual spot-check on 100 known cases; automated regression tests.

#### 5.3.2 Sky Coverage Reconstruction

Builds per-night HEALPix maps of which sky regions each survey observed.

```
Input:  MPC pointings database + survey metadata
Process:
  1. For each survey night, collect all pointings
  2. Rasterize FOVs onto HEALPix grid (NSIDE=64, ~1 deg² pixels)
  3. Record per-pixel: limiting magnitude, timestamp, survey
Output: Parquet: (night, healpix_id, survey, limiting_mag, time_range)
```

**Fallback (if MPC pointings are sparse):** Reconstruct approximate coverage from known survey patterns:
- ATLAS: full sky / 2 nights, V=19.7
- Pan-STARRS: ecliptic focus, declination-weighted
- CSS: northern ecliptic focus
- (Calibrate via known object recoveries)

#### 5.3.3 Feature Store

Materialized features keyed by `(candidate_id, evaluation_time)`.

**Feature families (full list in [Model Card](../05-ml/MODEL_CARD.md)):**

1. **Tracklet features (F-T):** digest2 scores (30 categories), apparent magnitude, rate of motion, curvature, observation count, arc length
2. **Sky position features (F-S):** ecliptic latitude/longitude, galactic latitude, solar elongation, lunar distance
3. **Cross-survey context features (F-X):** time since last coverage per survey, limiting mag of recent coverage, "would have been seen if MBA" probability
4. **Environmental features (F-E):** lunation, cloud cover (if available), Kp index, F10.7, days since last X-class flare
5. **Temporal features (F-M):** year, day-of-year, night fraction

Features are computed lazily and materialized on demand.

### 5.4 Bayesian Classifier

Full spec: [Model Card](../05-ml/MODEL_CARD.md). Here is the architectural summary.

#### 5.4.1 Mathematical Specification

We compute the posterior probability that a NEOCP candidate is a genuine NEO given observations:

$$
P(\text{NEO} \mid \mathcal{O}, \mathcal{X}, \mathcal{E}) = \frac{P(\mathcal{O} \mid \text{NEO}, \mathcal{X}, \mathcal{E}) \cdot P(\text{NEO} \mid \mathcal{X})}{P(\mathcal{O} \mid \mathcal{X}, \mathcal{E})}
$$

Where:
- $\mathcal{O}$ = tracklet features (digest2, magnitude, rate of motion, ...)
- $\mathcal{X}$ = cross-survey context (recent non-detections, coverage)
- $\mathcal{E}$ = environmental features (lunation, space weather, ...)

The denominator is computed by marginalizing over NEO/non-NEO/artifact hypotheses.

#### 5.4.2 Hierarchical Structure

```
Level 1: Population prior
  P(class ∈ {NEO, MBA, comet, artifact} | sky_position, H_estimate)
  — from NEOMOD3 for NEOs; from MPCORB density for MBAs

Level 2: Tracklet likelihood
  P(tracklet_features | class)
  — learned from labeled historical NEOCP data

Level 3: Cross-survey context likelihood  [NOVEL]
  P(non-detection in survey_k | class, coverage_k)
  — uses expected magnitude per class to compute detectability

Level 4: Environmental modulation
  P(detection | environmental_state)
  — learned from discovery-rate time series
```

#### 5.4.3 Inference

- **Training-time inference:** Full MCMC (NUTS sampler via numpyro) for hierarchy hyperparameters. Runtime: hours; offline.
- **Serving-time inference:** Amortized via a trained variational posterior, OR lookup-table approximation for common feature regions. Runtime: ≤100ms per candidate.

#### 5.4.4 Training Data

- **Source:** NEOCP candidates 2019–2023 with known dispositions (primary: Vereš et al. 2025 supplementary; fallback: reconstruct from MPEC archives)
- **Volume:** ~24,000 tracklets (15,591 NEO + 7,996 non-NEO in Vereš)
- **Validation:** 2024 candidates (~4,700 tracklets)
- **Test:** 2025–2026 candidates

### 5.5 Optimizer

**Problem:** Given a set of candidates and a telescope network with capabilities and constraints, assign candidates to telescope-time-slots to maximize expected information gain.

#### 5.5.1 Formulation

For candidate $j$, telescope $k$, time slot $t$:

$$
V_{jkt} = I_j \cdot B_{jkt} \cdot U_{jt} / C_{kt}
$$

Where:
- $I_j$ = importance (hazard-weighted, function of P(PHA))
- $B_{jkt}$ = expected benefit (reduction in orbital uncertainty from one observation)
- $U_{jt}$ = urgency (how fast opportunity degrades)
- $C_{kt}$ = cost (telescope time, including slew and setup)

**Integer Linear Program:**

$$
\max \sum_{j,k,t} x_{jkt} V_{jkt}
$$

Subject to:
- $\sum_j x_{jkt} \leq 1$ for all $k, t$ (one candidate per slot)
- $\sum_k \sum_t x_{jkt} \leq m_j$ (max observations per candidate)
- $\sum_j x_{jkt} \cdot \tau_{jkt} \leq T_{kt}$ (telescope time budget)
- $x_{jkt} \in \{0, 1\}$
- $x_{jkt} = 0$ if candidate $j$ is not observable from telescope $k$ at time $t$

#### 5.5.2 Solver Strategy

- **Small problems** (< 500 candidates, < 20 telescopes): exact ILP via PuLP + CBC
- **Large problems** (LSST-era scale): greedy approximation with provable bounds, or Lagrangian relaxation
- **Target:** Solution within 2% of optimum in ≤ 60s for realistic scenarios

#### 5.5.3 Observability Computation

For each (candidate, telescope, time) tuple:
- Compute candidate position via SPICE / astropy
- Check airmass < 2.5
- Check apparent magnitude within telescope's limiting magnitude
- Check solar elongation > 30°
- Check moon avoidance (> 20° from candidate)

### 5.6 Simulator

**Purpose:** End-to-end simulation of a night's NEOCP triage + follow-up process.

**Modes:**

1. **Historical replay:** Re-process a past night using our pipeline; compare outcomes to what actually happened
2. **LSST scenario:** Inject Rubin-shaped synthetic candidates; evaluate network response
3. **Stress test:** Parameter sweeps (increased contamination, degraded weather, telescope loss)

**Components:**

```
src/simulator/
├── candidate_generator.py   # Synthesizes NEOCP candidates per scenario
├── observation_model.py     # P(detection | magnitude, conditions)
├── orbit_evolution.py       # Updates orbit uncertainty given observations
├── weather_model.py         # Stochastic weather per site
├── metrics.py               # End-of-night metrics
└── scenarios/               # Pre-defined scenarios
```

**Metrics emitted per simulated night:**

- NEOs confirmed (count, fraction of true NEOs in input)
- Telescope hours spent on confirmed NEOs / non-NEOs / unresolved
- Hazardous objects missed (primary failure mode)
- Mean follow-up latency for confirmed NEOs
- Orbital uncertainty reduction per telescope-hour

### 5.7 Delivery Layer

**Python API (primary surface):**

```python
# neo_triage package structure
neo_triage/
├── __init__.py
├── classifier.py      # Classifier class
├── optimizer.py       # Optimizer class
├── simulator.py       # Simulator class
├── data/              # Data access helpers
├── features/          # Feature computation
├── io/                # File I/O
└── plotting/          # Paper figure generators
```

**CLI (secondary surface):**

Built with `typer`. Commands:
- `neo-triage ingest <source>` — run ingestion
- `neo-triage train` — train classifier
- `neo-triage rank --network=<n> --night=<date>` — produce ranking
- `neo-triage simulate --scenario=<s>` — run simulation
- `neo-triage reproduce-paper` — regenerate paper figures

**Artifact outputs:**

- Trained model checkpoints (`models/`)
- Paper figures (`paper/figures/`)
- Supplementary datasets (`release/`)
- Documentation site (`docs/` via MkDocs)

---

## 6. Technology Choices

### 6.1 Core Stack

| Layer | Choice | Rationale |
|-------|--------|-----------|
| Language | Python 3.12+ | Astronomical ecosystem (astropy, astroquery); data science tools; author expertise |
| Data frames | Polars (primary), pandas (compat) | Polars handles out-of-core; 10-100× faster; needed for 300M+ observation records |
| Storage format | Apache Parquet | Columnar; fast analytical queries; standard in astro ML |
| Sky grid | HEALPix (via healpy) | IAU-standard pixelization of the sphere |
| Time / coord | astropy | IAU-standard; handles all edge cases (leap seconds, precession) |
| Orbit propagation | rebound (primary), OpenOrb (validation) | rebound is well-maintained; supports parallel N-body |
| Bayesian modeling | numpyro (JAX backend) | GPU acceleration; modern NUTS; JAX autodiff |
| ML baselines | scikit-learn, XGBoost, LightGBM | Comparison with Vereš et al. 2025 |
| Optimization | PuLP + CBC (exact); custom greedy (approximate) | PuLP is open-source; CBC is free solver |
| Testing | pytest, hypothesis | Property-based + example-based |
| Linting | ruff, mypy | Fast modern tooling; type safety |
| CLI | typer | Ergonomic; auto-generates --help |
| Documentation | MkDocs + mkdocstrings | Renders from docstrings |
| Containerization | Docker | Reproducibility |
| CI | GitHub Actions | Free for OSS; standard |
| Paper | LaTeX (PSJ / A&A class) | Journal requirement |

### 6.2 Dependency Policy

- Pin all dependencies to exact versions in `requirements.txt`
- Use `uv` for fast, reproducible installs
- No dependencies on non-public registries
- Audit licenses: MIT/BSD/Apache/PSF only

---

## 7. Alternatives Considered

For each major decision, alternatives with rejection rationale.

### 7.1 Model Architecture

**Chosen:** Hierarchical Bayesian model with numpyro.

**Alternatives considered:**

| Alternative | Pro | Con | Why Rejected |
|-------------|-----|-----|--------------|
| Pure deep learning (transformer on tracklets) | Expressive | Opaque; hard to calibrate; needs more data than we have | Calibrated uncertainty is a hard requirement |
| Boosted trees (XGBoost) | Simple; strong baseline | No principled uncertainty; harder to incorporate hierarchical structure | Used as baseline, not primary |
| Gaussian processes | Calibrated; principled | Scales as O(n³); too slow for serving | Excluded by NFR-2.1 |
| Copy Vereš et al. 2025 exactly | Known to work | No novel contribution | Doesn't clear the "novelty" bar for publication |

### 7.2 Storage

**Chosen:** Parquet on local filesystem.

**Alternatives:**

| Alternative | Pro | Con | Why Rejected |
|-------------|-----|-----|--------------|
| PostgreSQL | Queries via SQL; familiar | Row-oriented is slow for analytical workloads on our scale | Analytical > transactional |
| DuckDB | Blazingly fast analytics over Parquet | Added dependency; not needed for our scale | Can add later if needed |
| Cloud storage (S3) | Scalable; durable | Costs money; adds latency; overkill | We're ~35 GB |
| Data lake warehouse (Iceberg/Delta) | Transactions; time travel | Complex; overkill for single-writer | Parquet + manifest files suffice |

### 7.3 Optimization Approach

**Chosen:** ILP (exact for small problems) + greedy heuristic (for large).

**Alternatives:**

| Alternative | Pro | Con | Why Rejected |
|-------------|-----|-----|--------------|
| Reinforcement learning | Can learn long-horizon strategies | Sample inefficient; hard to verify | Research scope creep; fallback if needed |
| MIP (commercial solvers) | Even faster | Gurobi/CPLEX costly or license-restricted | Open-source constraint |
| Pure greedy | Simple | Suboptimal; hard to bound | Used as approximation, not primary |

### 7.4 Paper Target Journal

**Chosen:** arXiv first; PSJ or A&A second.

**Alternatives:**

| Alternative | Pro | Con | Why Rejected |
|-------------|-----|-----|--------------|
| Icarus | High-impact in planetary science | Slower review; more traditional | PSJ has similar impact, open-access, faster |
| AJ | Broad astronomy audience | Less focused on planetary defense | Target audience is narrower |
| Nature Astronomy | High-impact | High rejection rate; not a great fit for methods papers | PSJ is a better fit for methods |
| JGR Planets | Covers planetary | Less astro community reach | PSJ is better |

---

## 8. Trade-offs

Explicit trade-offs we've accepted:

### 8.1 Batch vs Real-time

**Trade-off:** We are batch/offline-first. No streaming architecture.

**Reasoning:** The problem is well-posed at the per-night granularity. Building streaming adds complexity that doesn't serve the paper's scientific goals. v2 can retrofit real-time if adoption demands it.

**Cost:** Cannot respond to within-night updates. Acceptable for research validation, limiting for operational use.

### 8.2 Model Complexity vs Interpretability

**Trade-off:** We use a hierarchical Bayesian model that is more complex than a boosted tree but simpler than a deep learning model.

**Reasoning:** We need calibrated uncertainty (rules out most DL) and principled ways to incorporate priors (rules out pure feature-based ML). The hierarchical model is the minimum complexity that satisfies these requirements.

**Cost:** Slower training; more engineering work; harder to communicate than a decision tree.

### 8.3 Ground-based Focus in v1

**Trade-off:** v1 excludes NEO Surveyor (space-based IR, ~2028).

**Reasoning:** Launch timeline is after our paper timeline. Including it would be speculative.

**Cost:** Paper scope is "LSST era" not "full next-generation era". v2 work.

### 8.4 Simulated Validation vs Live Data

**Trade-off:** We validate primarily through simulation and historical replay, not live deployment.

**Reasoning:** Live deployment requires adoption from a telescope network — a chicken-and-egg problem solved in v2.

**Cost:** Reviewers may push back on "did you actually help anyone?" We counter with quantitative simulation results + case studies.

---

## 9. Testing & Validation

Full strategy: [09-testing/TEST_STRATEGY.md](../09-testing/TEST_STRATEGY.md).

### 9.1 Test Pyramid

```
           /\
          /  \    Paper reproducibility tests (few, slow)
         /----\
        / Int. \  Integration tests — pipeline end-to-end
       /--------\
      /  Unit    \  Unit tests — pure functions, model components
     /------------\
    /   Property   \  Property-based tests — schemas, invariants
   /----------------\
```

### 9.2 Validation Layers

1. **Code correctness:** Unit tests, property-based tests, CI linting
2. **Model correctness:** Ablation studies, calibration plots, convergence diagnostics
3. **Pipeline correctness:** Integration tests with fixture data; end-to-end smoke test
4. **Scientific correctness:** Reproduce known results (Vereš 2025 baseline), sanity checks on known objects
5. **Reproducibility:** `make reproduce-paper` regenerates all figures from scratch

### 9.3 Benchmarks

- Baseline: `digest2` score alone (current MPC practice)
- Stronger baseline: Vereš et al. 2025 ML models
- Must-beat target: Vereš et al. 2025 on non-NEO rejection
- Calibration target: ECE < 0.05

---

## 10. Rollout & Deployment

Full plan: [10-launch/LAUNCH_PLAN.md](../10-launch/LAUNCH_PLAN.md).

### 10.1 Phases

| Phase | Gate | Audience |
|-------|------|----------|
| α | Internal only; author validation | Author |
| β | Share draft with 2-3 domain experts | Close collaborators |
| Preprint | arXiv submission | Public |
| Journal | Peer review | Scientific community |
| v1.0 OSS | Tagged release + DOI | Follow-up observer community |

### 10.2 Success Gates

- α → β: MVP criteria met (see [PRD §4.1](../01-product/PRD.md#41-minimum-viable-paper-mvp))
- β → Preprint: Domain expert feedback addressed
- Preprint → Journal: arXiv feedback incorporated
- Journal → v1.0: Peer review complete

### 10.3 Rollback Strategy

Not applicable in the traditional sense — this is a research paper, not a service. Rollback mechanism: post-publication erratum / correction note if errors discovered.

---

## 11. Risks

### 11.1 Risk Register

| ID | Risk | Likelihood | Impact | Mitigation | Owner |
|----|------|-----------|--------|-----------|-------|
| R-1 | Competing paper published during research | Medium | High | Weekly arXiv monitoring; fast execution; distinctive angle | Author |
| R-2 | MPC NEOCP historical data access limited | Medium | High | Vereš 2025 supplementary data; MPEC archive reconstruction | Author |
| R-3 | MPC pointings data too sparse | Medium | High | Fallback: approximate coverage from survey metadata | Author |
| R-4 | Training data insufficient for hierarchical model | Medium | Medium | Start with simpler structure; add hierarchy incrementally | Author |
| R-5 | Space weather effect is null | Medium | Low | Null result still publishable; not primary contribution | Author |
| R-6 | Inference too slow for the performance target | Low | Medium | Amortized VI; lookup tables; JAX/GPU | Author |
| R-7 | ILP doesn't scale to LSST-era problems | Low | Medium | Greedy approximation fallback; documented | Author |
| R-8 | Paper rejected at PSJ | Low | Medium | Submit to A&A or AJ; arXiv preprint stands | Author |
| R-9 | Data source licensing / ToS | Low | High | All sources are explicitly open; verified in [Privacy](../07-security/PRIVACY.md) | Author |
| R-10 | Sorcha LSST simulator not accessible | Low | Medium | Build simplified Rubin detection model from published metadata | Author |
| R-11 | Scientific error in methods | Low | High | Multi-stage validation; peer review; reproducibility | Author |
| R-12 | Author burnout / timeline slip | Medium | Medium | Scope-cut plan: drop space weather section first | Author |

### 11.2 Kill Criteria

Circumstances under which we stop / pivot:

- A paper publishing essentially the same cross-survey context approach appears on arXiv before month 10
- After 3 months of data engineering, we cannot get training data better than raw `digest2` scores
- Hierarchical Bayesian model fails to converge despite multiple architectural attempts

In each case, scope-cut plan: publish a smaller paper focused on whichever component worked, or publish the dataset + pipeline alone as an infrastructure paper.

---

## 12. Open Questions

Questions left for future decision or RFC:

- **OQ-1:** Should we expose a REST API for the classifier, or Python-only in v1? (Leaning: Python-only.)
- **OQ-2:** Is MPC pointings data updated densely enough for our coverage reconstruction? (Research task in Phase 1.)
- **OQ-3:** How do we handle observer-reported magnitudes that are systematically biased? (Follow Vereš et al. 2015 corrections.)
- **OQ-4:** For the simulation: do we use Sorcha (LSST's survey simulator) or build our own? (Leaning: our own, simpler; validate subset against Sorcha if accessible.)
- **OQ-5:** What's the right threshold for "hazardous" in our ranking? (Conventional: PHA definition; may use continuous weighting.)
- **OQ-6:** Should we distinguish "unconfirmed" from "non-NEO" in classification? (Proposal: treat as separate class; validate empirically.)

---

## 13. Appendices

### 13.1 Glossary

See [99-appendix/GLOSSARY.md](../99-appendix/GLOSSARY.md).

### 13.2 References

See [99-appendix/REFERENCES.md](../99-appendix/REFERENCES.md).

### 13.3 Change Log

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-04-17 | Kacper Saks | Initial version |

### 13.4 Review Log

| Reviewer | Area | Status | Date | Comments |
|----------|------|--------|------|----------|
| TBD | Science | ⬜ | — | — |
| TBD | ML | ⬜ | — | — |
| TBD | Software | ⬜ | — | — |

---

**End of TDD.**
