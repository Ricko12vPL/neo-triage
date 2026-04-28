# Data Model: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |
| **Version** | 1.0 |

This document specifies the logical and physical data model for `neo-triage`. Schemas are normative; changes require RFC.

---

## 1. Schema Overview

### 1.1 Table Inventory

| Table | Purpose | Source | Volume | Update Freq |
|-------|---------|--------|--------|-------------|
| `neocp_candidates` | NEOCP tracklets with dispositions | MPC / Vereš 2025 | ~50K | Daily (historical) |
| `neo_catalog` | Confirmed NEO orbital + physical | JPL SBDB | ~40K | Daily |
| `mba_catalog` | Main belt asteroid catalog | MPC MPCORB | ~1.4M | Monthly |
| `observations` | Individual astrometric observations | MPC obs80 | ~300M | Continuous |
| `close_approaches` | Near-Earth close approach events | JPL CAD | ~1M | As NEOs discovered |
| `fireballs` | Bolide events | JPL / CNEOS | ~1K | Continuous |
| `sentry_list` | Impact risk entries | JPL Sentry | ~30 | Continuous |
| `scout_hazard` | Real-time NEOCP hazard assessments | JPL Scout | Variable | Real-time (when scraped) |
| `neowise_physical` | IR-derived diameters + albedos | NASA PDS | ~164K | Static |
| `taxonomy` | Spectral classifications | Literature | ~3K | Static |
| `space_weather` | DONKI events + NOAA indices | NASA / NOAA | ~10K events, decades | Continuous |
| `observatories` | Observatory codes + locations | MPC | ~2500 | Rarely |
| `pointings` | Telescope pointings | MPC Pointings | Growing | Continuous |
| `sky_coverage` | HEALPix per-night coverage | Derived | ~10M records | Daily |
| `features` | Computed features per candidate | Derived | Mirrors `neocp_candidates` | On train / serve |

### 1.2 Entity Relationship Diagram

```mermaid
erDiagram
    NEOCP_CANDIDATES ||--o{ OBSERVATIONS : "has"
    NEOCP_CANDIDATES ||--o| NEO_CATALOG : "resolves to (if confirmed NEO)"
    NEOCP_CANDIDATES ||--o| MBA_CATALOG : "resolves to (if confirmed MBA)"
    NEOCP_CANDIDATES ||--o{ SCOUT_HAZARD : "scored by"
    
    NEO_CATALOG ||--o{ CLOSE_APPROACHES : "has"
    NEO_CATALOG ||--o| NEOWISE_PHYSICAL : "characterized by"
    NEO_CATALOG ||--o| TAXONOMY : "classified as"
    NEO_CATALOG ||--o| SENTRY_LIST : "on risk list (if hazardous)"
    
    OBSERVATIONS }o--|| OBSERVATORIES : "from"
    POINTINGS }o--|| OBSERVATORIES : "from"
    POINTINGS ||--o{ SKY_COVERAGE : "contributes to"
    
    NEOCP_CANDIDATES ||--|| FEATURES : "has features"
    
    FIREBALLS }o--o| NEO_CATALOG : "may be linked to"
```

---

## 2. Table Schemas

Schemas use PyArrow / Polars types. Naming: `snake_case`. Primary keys bolded.

### 2.1 `neocp_candidates`

Historical NEOCP tracklets with final dispositions. Primary training data.

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| **`trksub`** | `string` | No | Submitter's tracklet subdesignation (unique key) |
| `mpc_packed_designation` | `string` | Yes | Final MPC packed designation, if confirmed |
| `submit_datetime` | `timestamp[ns, UTC]` | No | When tracklet was posted to NEOCP |
| `first_obs_datetime` | `timestamp[ns, UTC]` | No | First observation in tracklet |
| `last_obs_datetime` | `timestamp[ns, UTC]` | No | Last observation in tracklet |
| `n_observations` | `int32` | No | Number of observations in tracklet |
| `observatory_code` | `string` | No | MPC observatory code (discoverer) |
| `mean_ra_deg` | `float64` | No | Mean RA, J2000 (deg) |
| `mean_dec_deg` | `float64` | No | Mean Dec, J2000 (deg) |
| `mean_magnitude` | `float32` | Yes | Mean apparent magnitude |
| `magnitude_band` | `string` | Yes | Filter band (V, r, g, etc.) |
| `rate_of_motion_arcsec_min` | `float32` | No | Mean rate of motion |
| `position_angle_deg` | `float32` | Yes | Direction of motion |
| `arc_length_minutes` | `float32` | No | Time span of tracklet |
| `digest2_neo_noid` | `int16` | No | Primary digest2 NEO score (0-100) |
| `digest2_scores` | `struct` | No | All 30 digest2 category scores |
| `disposition` | `enum` | No | NEO, MBA, COMET, ARTIFACT, UNCONFIRMED |
| `disposition_confidence` | `enum` | No | HIGH (later re-observed), MEDIUM, LOW |
| `resolved_to_spkid` | `int64` | Yes | JPL SBDB SPK-ID if resolved |
| `days_to_resolution` | `float32` | Yes | Days between NEOCP post and disposition |
| `data_source` | `string` | No | MPC_DIRECT, VERES_2025, RECONSTRUCTED |
| `ingestion_timestamp` | `timestamp[ns, UTC]` | No | When record was ingested |

**Indexes:**
- Primary: `trksub`
- Secondary: `(submit_datetime, observatory_code)` for temporal queries
- Secondary: `disposition` for label queries

**Validation rules:**
- `n_observations >= 2` always
- `arc_length_minutes > 0`
- `digest2_neo_noid` in [0, 100]
- `disposition = 'NEO'` ⟹ `resolved_to_spkid IS NOT NULL`

**Partitioning:** By year of `submit_datetime`.

### 2.2 `neo_catalog`

All known NEOs with orbital and physical parameters.

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| **`spkid`** | `int64` | No | JPL SPK-ID |
| `designation` | `string` | No | Primary designation |
| `full_name` | `string` | Yes | Full name if named |
| `orbit_class` | `enum` | No | AMOR, APOLLO, ATEN, IEO, ATIRA |
| `pha_flag` | `boolean` | No | Potentially hazardous |
| `semi_major_axis_au` | `float64` | No | a |
| `eccentricity` | `float64` | No | e |
| `inclination_deg` | `float64` | No | i |
| `ascending_node_deg` | `float64` | No | Ω |
| `perihelion_arg_deg` | `float64` | No | ω |
| `mean_anomaly_deg` | `float64` | No | M |
| `epoch_jd` | `float64` | No | Epoch (Julian date, TDB) |
| `H_magnitude` | `float32` | No | Absolute magnitude |
| `G_slope` | `float32` | Yes | Slope parameter (typically 0.15) |
| `moid_au` | `float64` | Yes | Minimum orbit intersection distance |
| `data_arc_days` | `int32` | No | Span of observations |
| `n_observations_used` | `int32` | No | Count of observations in orbit fit |
| `condition_code` | `int8` | Yes | MPC uncertainty 0-9 |
| `first_observation_date` | `date` | Yes | First recorded observation |
| `last_observation_date` | `date` | Yes | Last recorded observation |
| `discovery_date` | `date` | Yes | Date of discovery |
| `discovery_observatory` | `string` | Yes | Discovery observatory code |
| `rms_arcsec` | `float32` | Yes | RMS of orbital fit residuals |
| `ingestion_timestamp` | `timestamp[ns, UTC]` | No | Record ingestion time |

**Indexes:**
- Primary: `spkid`
- Secondary: `orbit_class`
- Secondary: `pha_flag`

**Validation rules:**
- `semi_major_axis_au > 0`
- `eccentricity in [0, 1)` for closed orbits
- `inclination_deg in [0, 180]`
- `orbit_class = 'IEO'` ⟹ aphelion < 0.983 AU
- `pha_flag = true` ⟹ `moid_au < 0.05` AND `H_magnitude < 22`

### 2.3 `observations`

Per-observation astrometric records from MPC obs80 format.

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| `spkid` | `int64` | Yes | JPL SPK-ID (if object is known) |
| `designation` | `string` | No | MPC packed designation |
| `observation_datetime` | `timestamp[ns, UTC]` | No | UTC of observation |
| `ra_deg` | `float64` | No | RA J2000 (deg) |
| `dec_deg` | `float64` | No | Dec J2000 (deg) |
| `magnitude` | `float32` | Yes | Reported magnitude |
| `magnitude_band` | `string` | Yes | Filter |
| `observatory_code` | `string` | No | MPC observatory code |
| `observation_type` | `enum` | No | OPTICAL, RADAR, OCCULTATION |
| `astrometric_uncertainty_arcsec` | `float32` | Yes | If available |

**Indexes:**
- `(designation, observation_datetime)`
- `(observatory_code, observation_datetime)`

**Partitioning:** By year of `observation_datetime`.

**Volume note:** ~300M records. Stored in partitioned Parquet with column pruning. Queries should use predicate pushdown.

### 2.4 `close_approaches`

All predicted and past close approaches to major bodies.

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| `spkid` | `int64` | No | Object SPK-ID |
| `designation` | `string` | No | Object designation |
| `approach_datetime` | `timestamp[ns, UTC]` | No | Time of closest approach (TDB) |
| `approach_body` | `string` | No | Body approached (Earth, Moon, Mars, ...) |
| `distance_au` | `float64` | No | Nominal miss distance |
| `distance_min_au` | `float64` | No | Minimum miss distance (3-sigma) |
| `distance_max_au` | `float64` | No | Maximum miss distance (3-sigma) |
| `v_relative_km_s` | `float64` | No | Relative velocity at approach |
| `v_infinity_km_s` | `float64` | No | Velocity at infinity |
| `time_uncertainty_days` | `float32` | Yes | 3-sigma time uncertainty |
| `H_magnitude` | `float32` | Yes | Absolute magnitude |
| `estimated_diameter_m` | `float32` | Yes | Diameter estimate |
| `orbit_id` | `string` | No | JPL orbit solution ID |

**Indexes:** `(spkid, approach_datetime)`, `approach_datetime`.

### 2.5 `fireballs`

CNEOS fireball database entries.

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| **`event_datetime`** | `timestamp[ns, UTC]` | No | Time of peak brightness |
| `latitude_deg` | `float64` | Yes | Latitude |
| `latitude_direction` | `enum` | Yes | N, S |
| `longitude_deg` | `float64` | Yes | Longitude |
| `longitude_direction` | `enum` | Yes | E, W |
| `altitude_km` | `float32` | Yes | Altitude at peak brightness |
| `velocity_km_s` | `float32` | Yes | Pre-entry velocity |
| `vx_km_s` | `float32` | Yes | Velocity x-component |
| `vy_km_s` | `float32` | Yes | Velocity y-component |
| `vz_km_s` | `float32` | Yes | Velocity z-component |
| `total_radiated_energy_j` | `float64` | No | Total radiated optical energy (J) |
| `calculated_total_impact_energy_kt` | `float64` | No | Estimated kinetic energy (kt TNT) |
| `has_lightcurve` | `boolean` | No | Whether lightcurve data exists |
| `data_source` | `string` | No | USG, GLM, or other |

### 2.6 `sentry_list`

JPL Sentry impact risk entries.

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| **`spkid`** | `int64` | No | Object SPK-ID |
| `designation` | `string` | No | Designation |
| `impact_probability` | `float64` | No | Cumulative impact probability |
| `palermo_scale_max` | `float32` | No | Max Palermo scale value |
| `palermo_scale_cum` | `float32` | No | Cumulative Palermo scale |
| `torino_scale_max` | `int8` | No | Max Torino scale value |
| `impact_date_range_start` | `date` | No | Earliest possible impact |
| `impact_date_range_end` | `date` | No | Latest possible impact |
| `v_infinity_km_s` | `float32` | No | Relative velocity |
| `estimated_diameter_m` | `float32` | Yes | Diameter |
| `H_magnitude` | `float32` | No | Absolute magnitude |
| `last_observation_date` | `date` | No | Last observation |
| `n_observations` | `int32` | No | Observations in fit |
| `data_arc_days` | `int32` | No | Arc span |

### 2.7 `scout_hazard`

JPL Scout real-time hazard assessments for NEOCP candidates.

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| `trksub` | `string` | No | NEOCP tracklet subdesignation |
| `snapshot_datetime` | `timestamp[ns, UTC]` | No | When this Scout state was recorded |
| `n_observations` | `int32` | No | Observations at snapshot |
| `arc_minutes` | `float32` | No | Observation arc |
| `rating` | `int8` | No | 0-4 hazard rating |
| `neo_score` | `int16` | No | 0-100 |
| `pha_score` | `int16` | No | 0-100 |
| `geocentric_score` | `int16` | No | 0-100 |
| `cometary_score` | `int16` | No | 0-100 |
| `H_magnitude_estimate` | `float32` | Yes | H estimate |
| `moid_au_estimate` | `float32` | Yes | MOID estimate |
| `rms_arcsec` | `float32` | No | Fit RMS |
| `pos_uncertainty_arcmin` | `float32` | No | Plane-of-sky uncertainty |

### 2.8 `neowise_physical`

IR-derived physical properties.

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| **`spkid`** | `int64` | No | Object SPK-ID |
| `designation` | `string` | No | Designation |
| `diameter_km` | `float32` | No | Best-fit diameter |
| `diameter_error_km` | `float32` | No | Uncertainty |
| `albedo_v` | `float32` | Yes | Visible geometric albedo |
| `albedo_v_error` | `float32` | Yes | Albedo uncertainty |
| `albedo_ir` | `float32` | Yes | Near-IR albedo |
| `beaming_parameter` | `float32` | Yes | NEATM beaming parameter |
| `measurement_phase` | `enum` | No | CRYO_4BAND, CRYO_3BAND, POSTCRYO, REACTIVATION_Y1, ..., REACTIVATION_Y7 |
| `reference_doi` | `string` | No | Paper DOI |

### 2.9 `space_weather`

Unified space weather events from DONKI + NOAA daily indices.

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| **`event_id`** | `string` | No | DONKI-provided ID or synthetic |
| `event_type` | `enum` | No | CME, FLR, GST, IPS, SEP, MPC, RBE, HSS, DAILY |
| `event_datetime` | `timestamp[ns, UTC]` | No | Event time |
| `peak_datetime` | `timestamp[ns, UTC]` | Yes | Peak time if applicable |
| `end_datetime` | `timestamp[ns, UTC]` | Yes | End time if applicable |
| `flare_class` | `string` | Yes | For flares: A/B/C/M/X |
| `peak_flux` | `float32` | Yes | Flare peak X-ray flux |
| `cme_speed_km_s` | `float32` | Yes | CME velocity |
| `cme_half_angle_deg` | `float32` | Yes | CME half-angle |
| `kp_index` | `float32` | Yes | Geomagnetic index |
| `f107_flux` | `float32` | Yes | 10.7 cm solar flux |
| `sunspot_number` | `int32` | Yes | Daily SSN |
| `source_system` | `enum` | No | DONKI, NOAA_SWPC |

### 2.10 `observatories`

MPC observatory catalog.

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| **`code`** | `string` | No | MPC observatory code (3-4 chars) |
| `name` | `string` | No | Human-readable name |
| `longitude_deg` | `float64` | No | East longitude |
| `cos_phi` | `float64` | Yes | cos(geocentric latitude) × ρ/R |
| `sin_phi` | `float64` | Yes | sin(geocentric latitude) × ρ/R |
| `aperture_m` | `float32` | Yes | Primary aperture (best estimate) |
| `limiting_magnitude_v` | `float32` | Yes | Typical V-band limit |
| `is_survey` | `boolean` | Yes | Survey telescope flag |
| `is_follow_up` | `boolean` | Yes | Follow-up capable flag |
| `network` | `string` | Yes | LCO, ESA, CSS, independent, ... |

### 2.11 `pointings`

Per-pointing records from MPC Pointings DB.

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| `observatory_code` | `string` | No | MPC code |
| `pointing_datetime` | `timestamp[ns, UTC]` | No | Time of pointing |
| `duration_seconds` | `float32` | No | Exposure duration |
| `center_ra_deg` | `float64` | No | RA of pointing center |
| `center_dec_deg` | `float64` | No | Dec of pointing center |
| `fov_width_deg` | `float32` | Yes | FOV width |
| `fov_height_deg` | `float32` | Yes | FOV height |
| `limiting_magnitude` | `float32` | Yes | Reported limiting magnitude |
| `mode` | `enum` | No | SURVEY, FOLLOW_UP, TARGETED |

### 2.12 `sky_coverage`

Derived HEALPix coverage maps (NSIDE=64, ~1 deg² per pixel).

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| `night_date` | `date` | No | UTC date |
| `healpix_id` | `int32` | No | HEALPix pixel ID (NSIDE=64) |
| `survey` | `string` | No | Survey name |
| `limiting_magnitude_best` | `float32` | No | Best limiting mag achieved this night in this pixel |
| `first_covered_datetime` | `timestamp[ns, UTC]` | No | First coverage time |
| `last_covered_datetime` | `timestamp[ns, UTC]` | No | Last coverage time |
| `n_visits` | `int16` | No | Number of independent visits |
| `observation_band` | `string` | Yes | Filter |

**Partitioning:** By year of `night_date`.

### 2.13 `features`

Computed features for classifier input. One row per `(trksub, evaluation_time)`.

| Column | Type | Description |
|--------|------|-------------|
| `trksub` | `string` | Candidate ID |
| `evaluation_time` | `timestamp[ns, UTC]` | Point-in-time for feature computation |
| `feature_set_version` | `string` | Semver of feature definitions |
| `f_tracklet_*` | various | Tracklet features (F-T family) |
| `f_sky_*` | various | Sky position features (F-S family) |
| `f_xsurvey_*` | various | Cross-survey context features (F-X family) |
| `f_env_*` | various | Environmental features (F-E family) |
| `f_meta_*` | various | Temporal features (F-M family) |

Full feature list: [Model Card](../05-ml/MODEL_CARD.md#features).

---

## 3. Data Versioning

### 3.1 Version Naming

- Raw data: `v=YYYY-MM-DD` (retrieval date)
- Derived data: `v=YYYY-MM-DDTHHMMSS` + hash of input data versions
- Model-ready: tied to feature set semver + training data version

### 3.2 Retention

- Raw: retained indefinitely for reproducibility
- Derived: retained until paper publication + 1 year, then pruned
- Model checkpoints: tagged releases kept forever; interim pruned after 30 days

---

## 4. Data Quality Rules

Full spec: [DATA_QUALITY.md](./DATA_QUALITY.md).

Summary:

- All tables validated against Pydantic/Polars schema on write
- Cross-reference checks: every `spkid` in `neo_catalog` must exist in JPL SBDB at ingestion time
- Completeness checks: alerting if daily ingestion drops by > 50% from baseline
- Spot-checks against JPL SBDB Lookup for 100 random objects per ingestion

---

## 5. Access Patterns

### 5.1 Training Queries

```python
# Full labeled NEOCP dataset for training
(
    candidates
    .filter(col("submit_datetime") < split_date)
    .join(features, on="trksub")
    .select(feature_cols + ["disposition"])
)
```

### 5.2 Serving Queries

```python
# Single-candidate feature lookup
(
    features
    .filter(col("trksub") == trksub)
    .filter(col("evaluation_time") == eval_time)
)
```

### 5.3 Sky Coverage Queries

```python
# Was this pixel covered by any survey in the past N hours?
(
    sky_coverage
    .filter(col("healpix_id") == pix)
    .filter(col("last_covered_datetime") > now - timedelta(hours=N))
)
```

---

## 6. Data Model Changelog

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-04-17 | Initial schemas |
