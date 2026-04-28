# Data Quality: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |

Data quality standards, validation rules, and SLAs on ingested and derived data. Complements [DATA_MODEL.md](./DATA_MODEL.md) and [INGESTION.md](./INGESTION.md).

---

## 1. Quality Dimensions

We evaluate data across six standard dimensions (DAMA):

| Dimension | Definition | Example |
|-----------|-----------|---------|
| **Accuracy** | Does the value match reality? | `spkid` resolves to correct JPL object |
| **Completeness** | Are required fields present? | `disposition` populated for all confirmed candidates |
| **Consistency** | Is data internally coherent? | `orbit_class = APOLLO` ⟹ `a > 1 AU` |
| **Timeliness** | Is data fresh enough? | Latest ingestion ≤ 7 days old for recent analyses |
| **Uniqueness** | No spurious duplicates? | `spkid` unique in `neo_catalog` |
| **Validity** | Does value conform to type/range? | `H_magnitude` in reasonable range [-5, 35] |

---

## 2. Validation Framework

### 2.1 Three Layers

```
Layer 1: SCHEMA validation     — types, nullability, basic constraints
Layer 2: SEMANTIC validation   — cross-field invariants, referential integrity
Layer 3: STATISTICAL validation — drift detection, outlier flags
```

All three run on every ingestion and every write to processed tables.

### 2.2 Implementation

Schema validation via Polars-native types + Pydantic models for complex constraints:

```python
class NeoCatalogRow(BaseModel):
    spkid: int = Field(ge=0)
    designation: str = Field(min_length=1)
    orbit_class: Literal["AMOR", "APOLLO", "ATEN", "IEO", "ATIRA"]
    pha_flag: bool
    semi_major_axis_au: float = Field(gt=0, lt=100)
    eccentricity: float = Field(ge=0, lt=1)
    inclination_deg: float = Field(ge=0, le=180)
    H_magnitude: float = Field(gt=-10, lt=40)
    moid_au: float | None = Field(ge=0, le=10)
    
    @model_validator(mode='after')
    def validate_pha_consistency(self):
        if self.pha_flag:
            assert self.moid_au is not None and self.moid_au < 0.05
            assert self.H_magnitude < 22
        return self
```

### 2.3 Failure Modes

| Severity | Action |
|----------|--------|
| CRITICAL | Reject ingestion; no data written; alert |
| ERROR | Quarantine affected rows; process remainder; alert |
| WARNING | Flag rows; continue; log for review |
| INFO | Metric emitted; no action |

---

## 3. Per-Table Quality Rules

### 3.1 `neocp_candidates`

**Schema invariants:**
- `n_observations >= 2`
- `arc_length_minutes > 0`
- `digest2_neo_noid` in [0, 100]

**Semantic invariants:**
- `disposition = 'NEO'` ⟹ `resolved_to_spkid IS NOT NULL`
- `days_to_resolution >= 0` when disposition is not UNCONFIRMED
- `first_obs_datetime <= last_obs_datetime <= submit_datetime`

**Completeness thresholds:**
- `observatory_code`: 100%
- `mean_ra_deg`, `mean_dec_deg`: 100%
- `mean_magnitude`: ≥ 95%
- `disposition`: ≥ 95% for records older than 90 days

### 3.2 `neo_catalog`

**Schema invariants:**
- `semi_major_axis_au > 0`
- `eccentricity in [0, 1)` (closed orbits only)
- `H_magnitude` in [-5, 40]

**Semantic invariants:**
- `pha_flag = true` ⟹ `moid_au < 0.05` AND `H_magnitude < 22`
- `orbit_class = 'ATEN'` ⟹ `semi_major_axis_au < 1`
- `orbit_class = 'IEO'` ⟹ aphelion < 0.983 AU
- `data_arc_days >= 0`

**Referential integrity:**
- Every `spkid` resolvable via JPL SBDB Lookup (spot-check 100 random per ingestion)

### 3.3 `observations`

**Schema invariants:**
- `ra_deg` in [0, 360)
- `dec_deg` in [-90, 90]
- `observation_datetime` not in future

**Semantic invariants:**
- `observatory_code` exists in `observatories` table
- `designation` follows MPC format convention

**Quality flags:**
- `astrometric_uncertainty_arcsec > 5` → flagged as low-quality
- `magnitude` absent when `observation_type='OPTICAL'` → flagged

### 3.4 `close_approaches`

**Schema invariants:**
- `distance_au > 0`
- `distance_min_au <= distance_au <= distance_max_au`
- `v_relative_km_s >= 0`
- `v_infinity_km_s >= 0`

**Semantic invariants:**
- `approach_body` in known set (Earth, Moon, Mars, Venus, ...)
- `spkid` exists in `neo_catalog`

### 3.5 `sky_coverage`

**Schema invariants:**
- `healpix_id` in [0, npix) where npix = 12 × NSIDE²
- `limiting_magnitude_best > 0`
- `first_covered_datetime <= last_covered_datetime`
- `n_visits > 0`

**Semantic invariants:**
- Total sky coverage per night shouldn't exceed survey's documented nightly coverage
- Limiting magnitudes within plausible ranges for known surveys

### 3.6 `features`

**Schema invariants:**
- `trksub` matches entry in `neocp_candidates`
- `evaluation_time` not in future
- All feature values non-NaN (null allowed but not NaN)

**Semantic invariants:**
- Feature set version matches expected for the data version
- `f_sky_solar_elongation >= 0` (by definition of absolute angle)

---

## 4. Drift Detection

### 4.1 Distribution Drift

On every ingestion, compare key distributions to rolling baseline (past 30 days):

| Check | Test | Alert Threshold |
|-------|------|-----------------|
| Candidate count / day | z-score vs baseline | |z| > 3 |
| NEO fraction | Proportion test | p < 0.01 |
| Median magnitude | KS test | D > 0.1 |
| Observatory mix | Chi-squared | p < 0.01 |

Alerts do not block ingestion; they trigger investigation.

### 4.2 Schema Drift

If upstream source changes format:
- Parser fails → ingestion fails loudly
- Add regression test reproducing the failure
- Update parser; re-run ingestion

### 4.3 Model-relevant Drift

Separately monitored via calibration checks (see [MODEL_CARD.md §7.1](../05-ml/MODEL_CARD.md#71-calibration-monitoring)).

---

## 5. Data SLAs

| Data | Freshness Target | Notes |
|------|-----------------|-------|
| `mpc_mpcorb` | ≤ 35 days old | MPC publishes monthly |
| `neo_catalog` (from SBDB) | ≤ 7 days old | For analyses on recent NEOs |
| `observations` | ≤ 35 days old | MPC publishes monthly |
| `space_weather` | ≤ 3 days old | DONKI/NOAA publish daily |
| `sky_coverage` (derived) | ≤ 7 days old | Depends on pointings source |

SLAs degrade if upstream is unavailable; we serve stale data with a warning log.

---

## 6. Quality Reports

Each ingestion produces a quality report (JSON) in the manifest:

```json
{
  "source_id": "S-05",
  "ingestion_timestamp": "2026-04-17T14:32:15Z",
  "record_count": 39847,
  "record_count_delta_vs_previous": "+23",
  "record_count_delta_vs_baseline": "+0.06%",
  "schema_validation": "PASSED",
  "semantic_validation": "PASSED",
  "statistical_validation": {
    "distribution_drift": "WITHIN_BOUNDS",
    "ks_test_magnitude": {"d": 0.03, "p": 0.18}
  },
  "completeness": {
    "H_magnitude_null_rate": 0.002,
    "moid_au_null_rate": 0.015
  },
  "quality_flags_total": 8,
  "manual_review_recommended": false
}
```

---

## 7. Remediation Procedures

### 7.1 Corrupted Ingestion

Symptoms: validation fails.

1. Inspect logs for failing rule
2. Determine scope (source-wide, specific records)
3. If source format changed: update parser; reingest
4. If transient upstream issue: retry
5. If persistent: file issue; use last known good version

### 7.2 Downstream Data Corruption

Symptoms: derived table fails validation.

1. Identify upstream source
2. Check upstream quality report
3. Regenerate derived with fresh upstream
4. If corruption persists, rollback to last-good derived version

### 7.3 Training Data Corruption

Symptoms: model training fails or produces degraded metrics.

1. Compare training data version vs baseline
2. Run quality report on training set
3. If validation fails, block training; remediate data first
4. If validation passes but metrics degraded, triage as model issue

---

## 8. Testing

See [TEST_STRATEGY.md §5](../09-testing/TEST_STRATEGY.md#5-tooling).

Quality rules have dedicated tests:

```python
def test_pha_flag_consistency_enforced():
    """Rows claiming pha_flag=True must have moid_au < 0.05 and H < 22."""
    df = pl.DataFrame([{
        "pha_flag": True,
        "moid_au": 0.10,  # Violates!
        "H_magnitude": 20.0,
        ...
    }])
    report = validate_neo_catalog(df)
    assert not report.passed
    assert "pha_consistency" in [issue.rule for issue in report.issues]
```

---

## 9. Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-04-17 | Initial quality rules |
