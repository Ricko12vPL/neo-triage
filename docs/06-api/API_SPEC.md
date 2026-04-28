# API Specification: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |
| **Version** | 1.0 |

This document specifies the Python API and CLI for `neo-triage` v1. For the model spec, see [Model Card](../05-ml/MODEL_CARD.md).

---

## 1. Overview

`neo-triage` exposes three surfaces:

1. **Python API** — primary; for researchers and integrators
2. **CLI** — secondary; for operators and shell users
3. **Jupyter notebooks** — tertiary; for paper reproducibility

v1 does **not** expose HTTP/gRPC services. That is v2 scope.

---

## 2. Python API

### 2.1 Top-level Package

```python
import neo_triage as nt

# Version
nt.__version__  # "0.1.0"

# Main classes
nt.Classifier
nt.Optimizer
nt.Simulator
nt.Dataset
```

### 2.2 Classifier API

```python
class Classifier:
    """
    Bayesian classifier for NEOCP candidates.
    
    Produces calibrated P(class) posteriors with uncertainty.
    """
    
    @classmethod
    def from_pretrained(cls, version: str = "latest") -> "Classifier":
        """
        Load a pretrained model from tagged release.
        
        Args:
            version: Semver string or "latest". Examples: "v1.0", "latest"
        
        Returns:
            Classifier instance with loaded weights.
        
        Raises:
            ModelNotFoundError: if version unknown
            VersionCompatibilityError: if model version is incompatible with code version
        """
    
    @classmethod
    def from_checkpoint(cls, path: Path | str) -> "Classifier":
        """Load from local checkpoint file."""
    
    def predict(
        self,
        candidates: CandidateBatch,
        context: ContextSnapshot | None = None,
        return_posterior: bool = True,
    ) -> Predictions:
        """
        Classify candidates.
        
        Args:
            candidates: Batch of NEOCP candidates with features
            context: Current environment state (sky coverage, space weather).
                     If None, uses candidate's recorded context.
            return_posterior: If True, return full posterior samples; else MAP only
        
        Returns:
            Predictions with:
              - class probabilities per candidate
              - posterior samples (if return_posterior)
              - credible intervals
              - model metadata
        
        Raises:
            FeatureMissingError: if required features absent from input
            DriftDetectedError: if input distribution is out-of-training
        """
    
    def explain(
        self,
        candidate: Candidate,
        method: Literal["shap", "ablation"] = "shap",
    ) -> Explanation:
        """Produce feature attribution for a single candidate."""
    
    @property
    def model_version(self) -> str: ...
    
    @property
    def training_data_version(self) -> str: ...
    
    @property
    def calibration_metrics(self) -> CalibrationReport:
        """Calibration metrics from training-time evaluation."""
```

### 2.3 Optimizer API

```python
class Optimizer:
    """
    Follow-up target allocation optimizer.
    """
    
    def __init__(
        self,
        network: TelescopeNetwork,
        objective: Literal["info_gain", "hazard_weighted", "custom"] = "info_gain",
        solver: Literal["exact", "greedy", "auto"] = "auto",
    ):
        """
        Args:
            network: Configuration of participating telescopes
            objective: Optimization objective type
            solver: "exact" for ILP, "greedy" for approximation, "auto" selects based on size
        """
    
    def allocate(
        self,
        candidates: CandidateBatch,
        posteriors: Predictions,
        night: date,
        time_budget_seconds: float = 60,
    ) -> Schedule:
        """
        Produce an allocation schedule.
        
        Args:
            candidates: Candidates to consider
            posteriors: Classifier posteriors for those candidates
            night: The observation night (UTC)
            time_budget_seconds: Max time to spend solving; falls back to greedy
        
        Returns:
            Schedule with per-telescope observation list, justifications,
            and summary metrics (expected info gain, expected NEO confirmations)
        """
    
    def rank_per_station(
        self,
        candidates: CandidateBatch,
        posteriors: Predictions,
        station: Telescope,
        time: datetime,
    ) -> RankedList:
        """Produce a ranked list for a single station at a specific time."""
```

### 2.4 Simulator API

```python
class Simulator:
    """
    End-to-end simulator for scenario evaluation.
    """
    
    def __init__(
        self,
        scenario: Scenario,
        classifier: Classifier,
        optimizer: Optimizer,
        seed: int | None = None,
    ):
        """
        Args:
            scenario: Pre-defined or custom scenario
            classifier: Classifier to evaluate
            optimizer: Optimizer to evaluate
            seed: Random seed for reproducibility
        """
    
    def run(
        self,
        n_nights: int = 1,
        verbose: bool = False,
    ) -> SimulationResult:
        """
        Run the scenario for n_nights.
        
        Returns:
            SimulationResult with per-night metrics, aggregate statistics,
            and detailed event log.
        """
    
    def run_historical(
        self,
        date_range: tuple[date, date],
    ) -> HistoricalReplayResult:
        """Replay historical data through the current pipeline."""
```

### 2.5 Dataset API

```python
class Dataset:
    """Access to processed data artifacts."""
    
    @classmethod
    def load(cls, path: Path | str | None = None) -> "Dataset":
        """Load from default location or explicit path."""
    
    @property
    def neocp_candidates(self) -> pl.LazyFrame: ...
    
    @property
    def neo_catalog(self) -> pl.LazyFrame: ...
    
    @property
    def observations(self) -> pl.LazyFrame: ...
    
    @property
    def sky_coverage(self) -> pl.LazyFrame: ...
    
    @property
    def space_weather(self) -> pl.LazyFrame: ...
    
    def version(self) -> str:
        """Data version string."""
```

### 2.6 Data Types

Core dataclasses (using `pydantic`):

```python
@dataclass
class Candidate:
    trksub: str
    observatory_code: str
    first_observation: datetime
    features: dict[str, float | None]
    # ...

@dataclass
class Predictions:
    probabilities: pl.DataFrame  # rows=candidates, cols=class probs
    posterior_samples: np.ndarray | None  # [n_samples, n_candidates, n_classes]
    credible_intervals: pl.DataFrame
    model_version: str
    computed_at: datetime

@dataclass
class Schedule:
    night: date
    per_telescope: dict[str, list[ScheduledObservation]]
    total_info_gain: float
    expected_neo_confirmations: float
    solver_used: str
    solve_time_seconds: float

@dataclass  
class ScheduledObservation:
    candidate_trksub: str
    start_time: datetime
    expected_magnitude: float
    observability_confidence: float
    rationale: str  # Human-readable
```

### 2.7 Exception Hierarchy

```python
class NeoTriageError(Exception):
    """Base exception."""

class ModelError(NeoTriageError): ...
class ModelNotFoundError(ModelError): ...
class VersionCompatibilityError(ModelError): ...
class DriftDetectedError(ModelError): ...

class DataError(NeoTriageError): ...
class FeatureMissingError(DataError): ...
class SchemaViolationError(DataError): ...
class DataVersionError(DataError): ...

class OptimizerError(NeoTriageError): ...
class InfeasibleProblemError(OptimizerError): ...
class SolverTimeoutError(OptimizerError): ...

class IngestionError(NeoTriageError): ...
class SourceUnavailableError(IngestionError): ...
class ValidationFailedError(IngestionError): ...
```

All exceptions include structured context via the `context` attribute.

---

## 3. CLI Specification

### 3.1 Top-level Commands

```
neo-triage [--version] [--help] <command> [<args>]

Commands:
  ingest       Ingest data from a source
  train        Train the classifier
  rank         Produce follow-up ranking for a network
  simulate     Run a simulation scenario
  reproduce    Reproduce paper results
  dataset      Inspect / export data
  doctor       Diagnose environment
```

### 3.2 `neo-triage ingest`

```
Usage: neo-triage ingest <source> [options]

Sources:
  all              Run all connectors
  S-01, S-02, ... Run specific connector
  mpc              All MPC sources
  jpl              All JPL sources
  nasa             All NASA sources

Options:
  --since=<date>   Incremental: only fetch records after <date>
  --dry-run        Validate only; do not write
  --config=<path>  Config override
  --parallel       Run independent sources in parallel (default)
  --serial         Force serial execution

Output:
  Progress bar(s); final summary with record counts, durations,
  success/fail per source. Manifest files written to data/raw/*/v=*/
```

### 3.3 `neo-triage train`

```
Usage: neo-triage train [options]

Options:
  --config=<path>       Hydra config (default: conf/model/bayesian_v1.yaml)
  --data-version=<v>    Pin training data version (default: latest)
  --seed=<int>          Random seed (default: 42)
  --output=<path>       Checkpoint output path (default: models/)
  --skip-validation     Skip validation-set evaluation
  --gpu                 Use GPU if available
  --quick               Short training run (dev mode)

Output:
  Training logs, live loss curves, final validation metrics.
  Checkpoint saved to output path with metadata.
```

### 3.4 `neo-triage rank`

```
Usage: neo-triage rank --network=<n> --night=<date> [options]

Required:
  --network=<name>     Telescope network config (lco|esa|css|global|<path>)
  --night=<YYYY-MM-DD> UTC night (observation start)

Options:
  --model=<version>    Classifier version (default: latest)
  --top-n=<int>        Return top N candidates (default: all)
  --format=<fmt>       csv|json|table (default: table)
  --output=<path>      Write to file (default: stdout)
  --with-explanations  Include per-candidate explanations

Output:
  Ranked list with columns:
    rank, trksub, P(NEO), P(PHA), apparent_mag, window_start,
    window_end, recommended_exposure_s, rationale
```

### 3.5 `neo-triage simulate`

```
Usage: neo-triage simulate --scenario=<s> [options]

Scenarios:
  historical-2024        Replay 2024 with our pipeline
  lsst-y1                Simulate LSST Year 1
  lsst-y5                Simulate LSST Year 5
  neo-surveyor-added     Add NEO Surveyor to LSST
  stress-weather         Degraded weather scenario
  <path>                 Custom scenario YAML

Options:
  --n-nights=<int>      Nights to simulate (default: 30)
  --seed=<int>          Seed (default: 42)
  --output=<dir>        Output directory (default: results/)
  --metrics-only        Suppress event log; metrics only
```

### 3.6 `neo-triage reproduce`

```
Usage: neo-triage reproduce [options]

Options:
  --paper-version=<v>   Which paper version (default: submitted)
  --figures-only        Regenerate figures only (skip retraining)
  --output=<dir>        Output directory

Output:
  Full reproduction: data ingestion -> training -> evaluation -> figures
  Expected runtime: ~48h on commodity hardware, ~8h with GPU
```

### 3.7 `neo-triage doctor`

```
Usage: neo-triage doctor

Checks environment:
  ✓ Python version
  ✓ Key packages installed
  ✓ Environment variables (NASA_API_KEY etc.)
  ✓ Disk space
  ✓ External API reachability
  ✓ Data directory writable
  ✓ Git repo status

Output: pass/fail per check, suggested fixes.
```

---

## 4. Input / Output Formats

### 4.1 Schedule Output (JSON)

```json
{
  "schema_version": "1.0",
  "night_utc": "2026-05-12",
  "generated_at": "2026-05-12T19:23:41Z",
  "model_version": "v1.0",
  "network": "lco",
  "summary": {
    "n_candidates_considered": 127,
    "n_scheduled": 42,
    "expected_info_gain_total": 23.4,
    "expected_neo_confirmations": 8.7,
    "solver_used": "exact_ilp",
    "solve_time_seconds": 14.2
  },
  "by_telescope": {
    "V37": {
      "telescope_name": "LCO FTN Haleakala 2m",
      "observations": [
        {
          "candidate_trksub": "P21abCx",
          "start_time_utc": "2026-05-12T19:45:00Z",
          "exposure_seconds": 120,
          "expected_V_magnitude": 21.3,
          "expected_rate_arcsec_min": 1.8,
          "prob_neo": 0.72,
          "prob_pha": 0.12,
          "prob_neo_ci_90": [0.58, 0.85],
          "expected_info_gain_bits": 1.3,
          "rationale": "High P(NEO); last covered by ATLAS 6h ago to V=19.7 (non-detection informative)"
        }
      ]
    }
  }
}
```

### 4.2 Classifier Output Schema

```json
{
  "schema_version": "1.0",
  "model_version": "v1.0",
  "computed_at": "2026-05-12T19:23:41Z",
  "predictions": [
    {
      "trksub": "P21abCx",
      "class_probabilities": {
        "NEO": 0.72,
        "MBA": 0.24,
        "COMET": 0.01,
        "ARTIFACT": 0.02,
        "UNCONFIRMED": 0.01
      },
      "credible_intervals_90": {
        "NEO": [0.58, 0.85],
        "MBA": [0.12, 0.38]
      },
      "map_class": "NEO",
      "uncertainty_entropy_bits": 1.12,
      "feature_importance_top_5": [
        {"feature": "f_tracklet_digest2_neo_noid", "contribution": 0.41},
        {"feature": "f_xsurvey_nondetection_prob_if_mba", "contribution": 0.24},
        {"feature": "f_tracklet_rate_of_motion", "contribution": 0.15},
        {"feature": "f_sky_ecliptic_latitude", "contribution": 0.12},
        {"feature": "f_env_lunation", "contribution": 0.08}
      ]
    }
  ]
}
```

---

## 5. Versioning & Compatibility

- **Semantic versioning** (semver) throughout: `MAJOR.MINOR.PATCH`
- **Model versions** decoupled from code versions: `model-v1.0`, `code-v0.3.2`
- **Data schema versions** separately tracked
- **Compatibility matrix** maintained in repo

### 5.1 Breaking Change Policy

- v0.x → v1.0: any breaking changes allowed
- v1.x → v1.y: backward-compatible only (add fields, don't remove)
- v1.x → v2.0: breaking changes allowed with migration guide

---

## 6. Performance Contracts

| Operation | Target | SLA (committed) |
|-----------|--------|-----------------|
| `Classifier.predict` (single candidate) | ≤ 50ms | ≤ 100ms |
| `Classifier.predict` (batch of 100) | ≤ 500ms | ≤ 1000ms |
| `Optimizer.allocate` (50 telescopes, 500 candidates) | ≤ 30s | ≤ 60s |
| `Simulator.run` (one night) | ≤ 3 min | ≤ 5 min |
| `ingest S-01` | ≤ 3 min | ≤ 5 min |
| Full paper reproduction | ≤ 8h (GPU) | ≤ 48h (CPU) |

---

## 7. Stability Guarantees

**v1.0 public API stability:**
- `nt.Classifier.predict` — stable
- `nt.Optimizer.allocate` — stable
- `nt.Simulator.run` — stable
- Data schemas (DATA_MODEL.md) — stable
- CLI top-level commands — stable

**No stability guarantee (may change between minor versions):**
- Private modules (underscored)
- Simulator scenario internals
- Feature engineering internals
- Training procedure details

---

## 8. Example Usage

### 8.1 End-to-end from Python

```python
import neo_triage as nt
from datetime import date

# Load data and model
data = nt.Dataset.load()
clf = nt.Classifier.from_pretrained("v1.0")

# Get tonight's candidates
candidates = data.neocp_candidates.filter(
    pl.col("submit_datetime").dt.date() == date.today()
).collect()

# Classify
predictions = clf.predict(candidates)

# Optimize allocation for LCO network
opt = nt.Optimizer(network=nt.networks.LCO)
schedule = opt.allocate(candidates, predictions, night=date.today())

# Export
schedule.to_json("tonight.json")
```

### 8.2 Paper reproduction via CLI

```bash
# Clone repo
git clone https://github.com/.../neo-triage.git
cd neo-triage

# Install
pip install -e .

# Set API key
export NASA_API_KEY=...

# Run doctor
neo-triage doctor

# Full reproduction (expect ~48h)
neo-triage reproduce --paper-version=v1.0
```
