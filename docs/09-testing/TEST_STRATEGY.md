# Test Strategy: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |

Testing strategy, coverage targets, and tooling for `neo-triage`.

---

## 1. Testing Philosophy

Five principles:

1. **Scientific correctness is non-negotiable.** Tests that verify scientific claims are mandatory before publication.
2. **Fast feedback.** Unit tests run in seconds; full suite under 10 minutes.
3. **Deterministic.** No flaky tests; fix or delete.
4. **Real data where it matters.** Integration tests use real fixture data, not mocks alone.
5. **Property-based for invariants.** Use hypothesis where properties are clear (schemas, math invariants).

---

## 2. Test Pyramid

```
                    ▲
                   /─\
                  / E2E \             ~5 tests
                 /───────\
                /  Repro  \           ~3 tests
               /───────────\
              / Integration \          ~50 tests
             /───────────────\
            /      Unit       \        ~500 tests
           /─────────────────────\
          /     Property-based     \   ~30 tests
         /─────────────────────────\
```

### 2.1 Target Distribution

| Layer | Count | Runtime | Purpose |
|-------|-------|---------|---------|
| Unit | ~500 | < 30s total | Pure functions, components |
| Property | ~30 | < 2 min total | Schemas, invariants, math |
| Integration | ~50 | < 5 min total | Pipelines with fixture data |
| Reproducibility | ~3 | ~4 hours (nightly CI) | End-to-end paper results |
| E2E | ~5 | ~15 min | Full user journey smoke |

---

## 3. Test Layers

### 3.1 Unit Tests

**Target:** 80% line coverage on critical modules, 60% on auxiliary.

**Location:** `tests/unit/` mirroring `src/` structure.

**Conventions:**
- One file per source module: `tests/unit/test_classifier.py`
- Uses pytest fixtures for shared setup
- No I/O except via `tmp_path`
- No network access

**Example:**

```python
def test_crossmatch_exact_trksub_wins_over_positional():
    """Exact trksub matches take precedence over positional fallback."""
    neocp = make_neocp_row(trksub="ABC123", ra=10.0, dec=20.0)
    mpcorb_exact = make_mpcorb_row(trksub="ABC123", ra=10.5, dec=20.5)
    mpcorb_near = make_mpcorb_row(trksub="XYZ789", ra=10.0, dec=20.0)
    
    result = crossmatch_neocp_to_mpc(
        neocp=pl.DataFrame([neocp]),
        mpcorb=pl.DataFrame([mpcorb_exact, mpcorb_near]),
        tolerance=Tolerance(positional_arcsec=5, temporal_s=60),
    )
    
    assert result["matched_designation"][0] == "ABC123"
```

### 3.2 Property-Based Tests

**Framework:** `hypothesis`

**Purpose:** Find edge cases in:
- Schema validation
- Mathematical invariants
- Data transformations

**Example:**

```python
from hypothesis import given, strategies as st

@given(st.floats(min_value=0.001, max_value=50.0))
def test_semi_major_axis_always_positive_in_orbit_class(a):
    """All orbit classes have consistent semi-major axis ranges."""
    orbit_class = classify_orbit_class(a=a, e=0.1, q=a*0.9)
    assert orbit_class in OrbitClass
    # Invariant: perihelion + aphelion = 2a
    assert abs((a*(1-0.1)) + (a*(1+0.1)) - 2*a) < 1e-10
```

### 3.3 Integration Tests

**Location:** `tests/integration/`

**Marker:** `@pytest.mark.integration`

**What they test:**
- Full pipelines with fixture data
- Schema consistency across joins
- Cross-module interactions

**Fixture data:**
- Stored in `tests/fixtures/` (committed to repo)
- Small samples representative of real data
- No PII, no sensitive content (all public sources anyway)

**Example:**

```python
@pytest.mark.integration
def test_full_ingestion_to_features_pipeline(tmp_path, fixture_data):
    """End-to-end: ingest → store → features → classifier-ready."""
    # Ingest from fixtures
    ingest_fixtures_to(tmp_path, fixture_data)
    
    # Run feature engineering
    features = compute_features(data_dir=tmp_path)
    
    # Validate
    assert features.schema == expected_schema
    assert len(features) == len(fixture_data.candidates)
    assert features["f_tracklet_digest2_neo_noid"].null_count() == 0
```

### 3.4 Reproducibility Tests

**Location:** `tests/reproducibility/`

**Marker:** `@pytest.mark.slow` (opt-in)

**Runtime:** Hours

**What they verify:**
- `make reproduce-paper` completes successfully
- Key figures match reference values within tolerance
- Numerical outputs are deterministic given seed

**When run:**
- Before every tagged release
- Nightly in CI on a dedicated runner

### 3.5 End-to-End Tests

**Location:** `tests/e2e/`

**Runtime:** ~15 min

**User journeys covered:**

| Test | User Journey |
|------|--------------|
| `test_e2e_train_then_predict` | Train small model → predict on new data |
| `test_e2e_rank_for_network` | Load model → rank candidates → output CSV |
| `test_e2e_simulate_historical_night` | Replay 2024-01-15 → metrics produced |
| `test_e2e_cli_doctor` | `neo-triage doctor` passes in clean env |
| `test_e2e_reproduce_figures_only` | Regenerate figures from saved artifacts |

---

## 4. Coverage Targets

| Module | Target |
|--------|--------|
| `neo_triage.classifier` | ≥ 85% |
| `neo_triage.optimizer` | ≥ 80% |
| `neo_triage.simulator` | ≥ 75% |
| `neo_triage.features` | ≥ 80% |
| `neo_triage.ingestion` | ≥ 70% (lots of external) |
| `neo_triage.io` | ≥ 90% |
| `neo_triage.cli` | ≥ 60% |
| **Overall** | ≥ 75% |

Measured with `pytest-cov`. Reported in CI.

---

## 5. Tooling

| Tool | Purpose |
|------|---------|
| `pytest` | Test runner |
| `pytest-cov` | Coverage reporting |
| `hypothesis` | Property-based testing |
| `pytest-xdist` | Parallel test execution |
| `pytest-benchmark` | Performance regression detection |
| `pytest-mock` | Mocking (used sparingly) |
| `responses` / `httpx-mock` | HTTP mocking for connectors |

---

## 6. CI Integration

### 6.1 On every PR

- `ruff check` (lint)
- `mypy src/` (type check)
- `pytest tests/unit/` + `tests/property/`
- `pytest tests/integration/`
- Coverage report

**Target:** all pass in < 10 min.

### 6.2 Nightly

- Full integration with live APIs (marker `@pytest.mark.live`)
- Reproducibility tests
- Benchmark suite (fail on > 10% regression)

### 6.3 Pre-release

- Full E2E
- Full reproducibility on clean environment
- Dependency audit (`pip-audit`)
- Documentation build check

---

## 7. Test Data Management

### 7.1 Fixtures

```
tests/fixtures/
├── ingestion/
│   ├── mpc/
│   │   └── mpcorb_sample.json
│   ├── jpl/
│   │   └── sbdb_sample.json
│   └── ...
├── models/
│   └── tiny_checkpoint.safetensors   # Small model for tests
├── scenarios/
│   └── mini_scenario.yaml
└── reference/
    ├── figure3_reference.npz          # Reference for reproducibility
    └── metrics_v1.0.json
```

### 7.2 Test Data Rules

- **Size:** < 10 MB per fixture file
- **Sensitivity:** Public data only (no concerns anyway)
- **Freshness:** Refresh fixtures quarterly if source formats evolve
- **Versioning:** Fixtures committed to git; rebuild script in `tests/fixtures/build.py`

---

## 8. Flakiness Policy

Zero tolerance:
- A test that fails intermittently is worse than no test
- First flake: investigate; fix or mark `@pytest.mark.skip` with issue
- Repeat offender: delete

CI retries are disabled — a flake fails the build.

---

## 9. Performance Regression

Benchmark suite runs nightly:

```python
@pytest.mark.benchmark
def test_classifier_inference_latency(benchmark, classifier, candidate_batch_100):
    result = benchmark(classifier.predict, candidate_batch_100)
    assert benchmark.stats.stats.mean < 0.5  # seconds
```

CI fails on > 10% regression from rolling baseline (last 7 days).

---

## 10. Mutation Testing (Aspirational)

Using `mutmut`. Run quarterly, not in CI.

Target: mutation score ≥ 70% on critical modules (classifier, optimizer math).

---

## 11. What We Don't Test

Explicit non-goals:

- **External service correctness.** We assume MPC/JPL return correct data.
- **Python stdlib.** Trust the standard library.
- **Upstream library behavior.** Trust astropy, numpy, polars.
- **GPU-specific code paths** without a GPU. Run on CPU only in CI.

---

## 12. Checklist for New Code

Before merge, every PR must have:

- [ ] Unit tests for new logic
- [ ] Integration test if crossing module boundaries
- [ ] Property test if there's an invariant
- [ ] Benchmark if performance-critical
- [ ] Coverage not regressing
- [ ] Documentation updated if public API changed
- [ ] Changelog entry
