# Component Deep Dives: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |

Deeper technical description of each system component. For high-level architecture, see [SYSTEM_ARCHITECTURE.md](./SYSTEM_ARCHITECTURE.md).

---

## 1. Ingestion Connectors

### 1.1 Responsibility

Each connector is an independent unit responsible for one upstream source.

### 1.2 Shared Abstractions

All connectors inherit from `Connector` base class:

```python
class Connector(ABC):
    source_id: str
    source_name: str
    source_url: str
    output_table: str
    update_frequency: Frequency
    
    def ingest(self, since: datetime | None = None) -> IngestionResult:
        raw = self._fetch_with_retry(since)
        df = self.parse(raw)
        report = self.validate(df)
        if not report.passed:
            raise ValidationFailedError(report)
        path = self._write(df)
        self._record_provenance(path, raw, df, report)
        return IngestionResult(path=path, report=report)
```

### 1.3 Per-Connector Notes

Detailed per-source specs: [INGESTION.md §2](../04-data/INGESTION.md#2-connector-specifications).

### 1.4 Internal Interfaces

- `Connector.fetch()` → bytes
- `Connector.parse()` → pl.DataFrame
- `Connector.validate()` → ValidationReport
- `Connector._write()` → Path (atomic: write temp, rename)
- `Connector._record_provenance()` → ManifestEntry

### 1.5 Extension Points

Adding a new source requires subclassing `Connector`, implementing the three abstract methods, and registering in `src/ingestion/registry.py`.

---

## 2. Storage Layer (Parquet Lakehouse)

### 2.1 Responsibility

Durable, versioned, queryable storage.

### 2.2 Logical Structure

```
data/
├── raw/<source>/v=<date>/<table>.parquet
├── processed/<derived>/v=<date>/<table>.parquet
└── features/v=<version>/<features>.parquet
```

### 2.3 Write Path

1. Caller constructs DataFrame
2. Schema validated against registered schema
3. Temp file written (`<target>.partial`)
4. Atomic rename to final path
5. Manifest written alongside
6. Read locks released

### 2.4 Read Path

1. Schema registry consulted
2. Parquet file opened with column projection (pushdown)
3. Predicates pushed to reader where possible (Polars lazy)
4. Lazy frame returned for downstream composition

### 2.5 Versioning Semantics

- Each write produces a new version directory
- Readers default to latest
- Pinning via explicit `version="v=2026-04-16"` argument

### 2.6 Garbage Collection

Disabled by default; opt-in via CLI: `neo-triage dataset --gc --keep-versions=N`. Last N versions retained per source.

---

## 3. Feature Engineering

### 3.1 Sub-component: Cross-Match Engine

**Purpose:** Link NEOCP tracklets to their eventual MPC designations.

**Algorithm:**
1. First-pass: exact `trksub` match across NEOCP and MPCORB
2. Second-pass: positional + temporal match within tolerance
3. Quality-flag ambiguous matches (multiple candidates within tolerance)

**Complexity:** O(N log N) via KD-tree spatial index.

### 3.2 Sub-component: Sky Coverage Reconstructor

**Purpose:** Build HEALPix maps of per-night survey coverage.

**Algorithm:**
1. For each pointing, compute FOV polygon on the celestial sphere
2. Rasterize polygon onto NSIDE=64 HEALPix grid
3. Per pixel, record: (night, survey, limiting_mag, t_coverage)
4. Aggregate via max-limiting-magnitude for the night

**Fallback:** If pointings too sparse, reconstruct approximate coverage from published survey cadence models.

### 3.3 Sub-component: Feature Store

**Purpose:** Materialize features keyed by `(candidate_id, evaluation_time)`.

**Semantics:**
- Features are point-in-time: no future information leaks in
- Feature set versioning via semver; breaking changes bump major
- Feature definitions declaratively specified in `src/features/definitions.py`

**Materialization:** Lazy. Computed on first request; cached via content hash.

---

## 4. Bayesian Classifier

### 4.1 Prior Module

Implements `P(class | sky_position, H_estimate)` using:
- NEOMOD3 population model for NEOs
- MPCORB density estimate for MBAs
- Static rates for comets/artifacts

Exposed as `numpyro.distributions` primitive.

### 4.2 Likelihood Modules

Each feature family has its own likelihood component:
- `TrackletLikelihood` — Gaussian mixtures over digest2 scores + continuous features
- `SkyPositionLikelihood` — conditionally on class
- `CrossSurveyLikelihood` — [novel] computes P(non-detection | class, coverage)
- `EnvironmentalLikelihood` — modulates detectability

### 4.3 Inference Engine

**Training:** NUTS with 4 chains, 2000 warmup + 2000 sample iterations. JAX/GPU-accelerated.

**Serving:** Amortized variational posterior trained to approximate MCMC posterior. Serving path is:
1. Compute features (≤ 10ms)
2. Run VI posterior forward pass (≤ 50ms)
3. Return class probabilities + CI (≤ 5ms)

Total: ≤ 65ms typical; ≤ 100ms at 95th percentile.

### 4.4 Calibration Layer

Post-hoc calibration via isotonic regression on validation set. Recomputed on every model release.

---

## 5. Optimizer

### 5.1 Value-of-Information Calculator

Computes expected information gain per (candidate, telescope, time) tuple.

**Formula:**

$V_{jkt} = I_j \cdot B_{jkt} \cdot U_{jt} / C_{kt}$

Where:
- $I_j$ = hazard-weighted importance
- $B_{jkt}$ = expected reduction in orbital uncertainty (bits)
- $U_{jt}$ = urgency (steepness of information decay)
- $C_{kt}$ = telescope cost (time including overhead)

### 5.2 Observability Computer

For each tuple:
- Compute candidate ephemeris at time t
- Check airmass constraint (< 2.5)
- Check magnitude vs telescope limit
- Check moon/sun distance constraints

Uses astropy for coordinate transforms.

### 5.3 Solver

Two paths:
- **Exact:** PuLP + CBC, suitable for ≤ 500 candidates × 20 telescopes
- **Greedy:** O(n log n) with provable (1 - 1/e) bound for submodular objectives

Auto-selection based on problem size.

### 5.4 Schedule Generator

Produces final Schedule object with per-telescope observation lists, rationale strings, and expected metrics.

---

## 6. Simulator

### 6.1 Candidate Generator

Scenarios produce synthetic NEOCP candidate streams:
- **Historical replay:** Emits real historical candidates with real timings
- **LSST year N:** Injects Rubin-shaped candidates (density, magnitude distribution, sky coverage from published Rubin cadence)
- **Stress:** Configurable multipliers for contamination, weather, etc.

### 6.2 Observation Model

Stochastic model of whether a pointing detects a given object:

$P(\text{detect}) = \Phi\left(\frac{L_k - V}{\sigma}\right)$

Where $L_k$ is limiting magnitude, $V$ is apparent magnitude, $\sigma$ captures noise floor.

### 6.3 Orbit Evolution

For simulated candidates:
- Start with broad orbital uncertainty
- Each successful observation reduces uncertainty via simplified information-theoretic update
- Crosses "confirmed" threshold when uncertainty sufficiently small

### 6.4 Weather Model

Per-site stochastic weather model. Calibrated against historical weather records where available (LCO sites, CSS, ATLAS sites).

### 6.5 Metrics Engine

Per-night outputs:
- NEOs confirmed (count, fraction)
- Telescope hours per outcome
- Hazardous objects missed
- Latency distribution

---

## 7. Delivery Layer

### 7.1 Python API

Full spec: [API_SPEC.md](../06-api/API_SPEC.md).

Public surface:
- `nt.Classifier`
- `nt.Optimizer`
- `nt.Simulator`
- `nt.Dataset`

### 7.2 CLI

Full spec: [API_SPEC.md §3](../06-api/API_SPEC.md#3-cli-specification).

Built with `typer`. All commands emit structured logs and exit codes (0=success, 1=user error, 2=system error).

### 7.3 Paper/Figure Generator

`neo_triage.plotting` module produces all paper figures from processed artifacts. Invoked via `neo-triage reproduce`.

---

## 8. Component Interaction Diagram

See [SYSTEM_ARCHITECTURE.md §3](./SYSTEM_ARCHITECTURE.md#3-c4-level-3-component-diagrams) for C4 Level 3 diagrams.

---

## 9. Component Ownership & Review

| Component | Primary Maintainer | Review Required For Changes |
|-----------|-------------------|----------------------------|
| Ingestion | Author | Author self-review + test fixture |
| Storage | Author | RFC for schema changes |
| Feature Eng. | Author | RFC for feature additions affecting model |
| Classifier | Author | RFC for architecture changes |
| Optimizer | Author | Paper-impact review for objective changes |
| Simulator | Author | Review for scenario correctness |
| Delivery | Author | Contract compatibility review |

---

## 10. Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-04-17 | Initial per-component descriptions |
