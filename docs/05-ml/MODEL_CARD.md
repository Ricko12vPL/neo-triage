# Model Card: NEO-Triage Bayesian Classifier v1

| | |
|---|---|
| **Model Name** | `neo-triage-bayesian-v1` |
| **Model Type** | Hierarchical Bayesian Classifier (4-level) |
| **Version** | 1.0 (planned) |
| **Author** | Kacper Saks |
| **Status** | DRAFT — to be populated post-training |
| **Last Updated** | 2026-04-17 |

This Model Card follows the template proposed by Mitchell et al. (2019) and adapted for scientific research software.

---

## 1. Model Details

### 1.1 Intended Use

**Primary use case:** Scoring NEOCP candidate tracklets to produce calibrated P(class | observations, context) posteriors for prioritizing follow-up observations.

**Intended users:**
- Professional follow-up observers at LCO, ESA NEOCC, CSS, and similar networks
- Amateur follow-up observers using MPC observatory codes
- Researchers studying NEO discovery and follow-up dynamics
- Planetary defense analysts at NASA CNEOS, ESA NEOCC

**Out-of-scope uses:**
- Direct computation of impact probabilities (use Scout/Sentry)
- Orbit determination (use JPL / Find_Orb)
- Observation scheduling of known, well-characterized NEOs (use other tools)
- Any safety-critical automated decision without human-in-the-loop

### 1.2 Model Architecture

Four-level hierarchical Bayesian model:

```
Level 1: Population Prior
  P(class | sky_position, H_estimate)
    class ∈ {NEO, MBA, COMET, ARTIFACT, UNCONFIRMED}
    Prior over classes derived from NEOMOD3 (NEOs), MPCORB density (MBAs),
    known comet population, historical artifact rates.

Level 2: Tracklet Likelihood  
  P(tracklet_features | class)
    Features: digest2 scores (30 categories), magnitude, rate of motion,
    curvature, arc length, observation count, observatory code
    Parameterized as class-conditional distributions; learned from
    historical labeled NEOCP data (2019-2023).

Level 3: Cross-Survey Context Likelihood [NOVEL CONTRIBUTION]
  P(non-detection in survey_k | class, coverage_k)
    If survey k covered this sky region in the last N hours to limiting mag L_k,
    the probability of non-detection differs by class:
      - NEO at magnitude V: depends on V vs L_k
      - MBA at magnitude V': depends on V' vs L_k (generally fainter)
    This term is the key differentiator vs existing approaches.

Level 4: Environmental Modulation
  P(detection | environmental_state)
    Lunation, cloud cover, Kp, F10.7, time since last major flare
    Modulates the survey detection probability in Level 3.
```

**Inference:** 
- **Training:** Full NUTS (No-U-Turn Sampler) via numpyro
- **Serving:** Amortized variational posterior q(class | features) trained to approximate MCMC posterior; enables ≤100ms inference

**Training framework:** numpyro (JAX-based)

**Parameters:** Approximately O(10³) latent parameters (hierarchical hyperparameters + class-conditional likelihood parameters)

### 1.3 Why Bayesian, Why Hierarchical

- **Bayesian:** Calibrated uncertainty is a hard requirement. Point estimates are dangerous in a safety-adjacent domain (planetary defense).
- **Hierarchical:** Allows principled incorporation of external knowledge (NEOMOD3 populations) as priors; shares statistical strength across small classes (comets, artifacts).
- **Not deep learning:** Training data is limited (~24K labeled tracklets). Deep models overfit; Bayesian structure regularizes.
- **Not boosted trees:** While we use XGBoost as a baseline, GBDTs don't produce calibrated posteriors without additional machinery; our cross-survey context is awkward to encode.

---

## 2. Features

### 2.1 Feature Families

#### F-T: Tracklet Features (derived from discovery observation)
| Feature | Type | Description |
|---------|------|-------------|
| `f_tracklet_digest2_neo_noid` | int16 | digest2 NEO-NoID score (0-100) |
| `f_tracklet_digest2_{category}` | int16 × 30 | All digest2 category scores |
| `f_tracklet_mean_magnitude` | float32 | Mean apparent magnitude in tracklet |
| `f_tracklet_magnitude_spread` | float32 | Max-min magnitude within tracklet |
| `f_tracklet_rate_of_motion` | float32 | Arcsec/min |
| `f_tracklet_position_angle` | float32 | Direction of motion (deg) |
| `f_tracklet_curvature_ratio` | float32 | Measure of non-linear motion |
| `f_tracklet_arc_length_min` | float32 | Time span of tracklet |
| `f_tracklet_n_observations` | int8 | Observation count |
| `f_tracklet_astrometric_residual` | float32 | RMS of best-fit orbit residuals |

#### F-S: Sky Position Features
| Feature | Type | Description |
|---------|------|-------------|
| `f_sky_ecliptic_latitude` | float32 | Ecliptic β |
| `f_sky_ecliptic_longitude_solar` | float32 | Ecliptic λ - λ_sun |
| `f_sky_galactic_latitude` | float32 | Galactic b (proxy for stellar confusion) |
| `f_sky_solar_elongation` | float32 | Degrees from Sun |
| `f_sky_lunar_distance` | float32 | Degrees from Moon |
| `f_sky_ra_deg` | float64 | RA J2000 |
| `f_sky_dec_deg` | float64 | Dec J2000 |

#### F-X: Cross-Survey Context Features [NOVEL]
| Feature | Type | Description |
|---------|------|-------------|
| `f_xsurvey_hours_since_ATLAS_coverage` | float32 | Null if never covered in recent window |
| `f_xsurvey_hours_since_CSS_coverage` | float32 | |
| `f_xsurvey_hours_since_PanSTARRS_coverage` | float32 | |
| `f_xsurvey_hours_since_Rubin_coverage` | float32 | (Once Rubin is operational) |
| `f_xsurvey_atlas_recent_limiting_mag` | float32 | Limiting mag in most recent coverage |
| `f_xsurvey_css_recent_limiting_mag` | float32 | |
| `f_xsurvey_panstarrs_recent_limiting_mag` | float32 | |
| `f_xsurvey_rubin_recent_limiting_mag` | float32 | |
| `f_xsurvey_n_coverages_24h` | int8 | Number of distinct surveys covering region in 24h |
| `f_xsurvey_expected_mba_density` | float32 | Expected MBA count in this region from MPCORB |
| `f_xsurvey_nondetection_prob_if_mba` | float32 | P(not detected by any recent survey | is MBA) |

#### F-E: Environmental Features
| Feature | Type | Description |
|---------|------|-------------|
| `f_env_lunation` | float32 | Fraction of Moon illuminated |
| `f_env_kp_index` | float32 | Current geomagnetic Kp |
| `f_env_f107_flux` | float32 | Daily F10.7 solar flux |
| `f_env_days_since_xflare` | float32 | Days since last X-class flare |
| `f_env_days_since_mflare` | float32 | Days since last M-class flare |
| `f_env_geomagnetic_storm_active` | bool | Kp ≥ 5 |

#### F-M: Temporal / Meta Features
| Feature | Type | Description |
|---------|------|-------------|
| `f_meta_year` | int16 | Calendar year (controls for catalog evolution) |
| `f_meta_day_of_year` | int16 | 1-366 (seasonal patterns) |
| `f_meta_observatory_network` | categorical | LCO, ESA, CSS, independent |

### 2.2 Feature Engineering Principles

- **No future leakage:** All features computed strictly from information available at the candidate's submission time
- **No label leakage:** Cross-matching to final disposition is only for training; features never include the label
- **Null handling:** Native null support via numpyro; no imputation that obscures missingness
- **Normalization:** Features normalized per-distribution within the model (no upfront scaling)

---

## 3. Training Data

### 3.1 Datasets

| Dataset | Purpose | Source | Size | Date Range |
|---------|---------|--------|------|-----------|
| Training | Model fitting | Vereš et al. 2025 supplementary | ~24K tracklets | 2019-2023 |
| Validation | Hyperparameter selection | Held out | ~5K tracklets | 2024 |
| Test | Final evaluation | Held out | TBD | 2025-2026 |

### 3.2 Class Distribution

Expected from Vereš et al. 2025:
- NEO: ~65% of labeled candidates
- Non-NEO (MBA primarily): ~35%
- Unconfirmed: handled as separate class (~11% of all candidates)

**Class imbalance mitigation:** Weight loss by inverse class frequency; use F1 / Matthews correlation for evaluation.

### 3.3 Training Data Caveats

- **Temporal bias:** Training data reflects the operational era of CSS, ATLAS, ZTF. Rubin behavior is *not* in training data; we extrapolate via simulation.
- **Discovery survey imbalance:** Some observatories contribute disproportionately to training data. Model may be biased toward their characteristics.
- **`unconfirmed` is mixed:** Some unconfirmed tracklets are genuine NEOs (Vereš 2018 suggests most are). We handle via separate class with mixture-model interpretation.

---

## 4. Evaluation

### 4.1 Metrics

| Metric | Target | Rationale |
|--------|--------|-----------|
| **NEO recall** at P_threshold=0.5 | ≥ 95% | Don't miss real NEOs |
| **PHA recall** at P_threshold=0.5 | ≥ 99% | Hard floor — cannot miss hazards |
| **Non-NEO rejection rate** at 95% NEO recall | > 85% | Beat Vereš et al. 2025 (80%) |
| **AUC-ROC** | ≥ 0.95 | Overall discriminative ability |
| **Expected Calibration Error (ECE)** | < 0.05 | Probabilities must be trustworthy |
| **Brier score** | < 0.10 | Proper scoring rule |
| **Posterior coverage** (90% CI) | 88-92% actual coverage | Honest uncertainty |

### 4.2 Evaluation Protocol

1. **Temporal hold-out:** Train on 2019-2023, validate on 2024, test on 2025-2026
2. **Comparison baselines:**
   - `digest2` NEO-NoID threshold (current MPC standard)
   - Vereš et al. 2025 GBM/SGD/NN models (re-trained on same splits)
   - Ablation: our model without F-X (cross-survey) features
3. **Significance testing:** Bootstrap (n=1000) for all metric comparisons; report 95% CI
4. **Per-subgroup analysis:** Evaluate separately by:
   - Discovery survey
   - Apparent magnitude bin
   - Ecliptic latitude band
   - Sky region (low vs high stellar density)

### 4.3 Failure Mode Analysis

We will produce and publish:

- **Confusion matrix** by true class
- **Calibration plot** (reliability diagram)
- **Feature importance** via permutation importance + SHAP
- **Hardest examples:** top 50 misclassified with context

---

## 5. Ethical Considerations

Following the Google Model Card template, we explicitly address:

### 5.1 Fairness

- **Not applicable in the human sense:** We classify asteroids, not people.
- **Observatory fairness:** The model may implicitly favor characteristics of surveys dominant in training data. This is a scientific consideration, not an equity concern; we report per-survey performance.
- **Amateur vs professional:** We want the ranking to be useful to both. We evaluate observability separately for small-aperture telescopes.

### 5.2 Safety

- **False negatives (missed NEO) are worse than false positives.** Our optimization target reflects this asymmetry.
- **Model is advisory, not autonomous.** Humans remain in the loop for final observation decisions.
- **Uncertainty is preserved:** Downstream optimization uses the full posterior, not just the MAP class.

### 5.3 Dual-use

Planetary defense is by nature protective. No dual-use concerns identified.

### 5.4 Privacy

No personal data is processed. Observer names in MPC submissions are already public.

### 5.5 Environmental

Training cost estimate: < 100 GPU-hours (modest). Much less than a typical LLM training run.

---

## 6. Known Limitations

### 6.1 Training Data Era

Model is trained on pre-LSST data. Rubin's candidate stream will differ from training distribution:
- Fainter candidates (to V~24.5 vs V~22.5)
- Southern hemisphere focus
- Different temporal cadence

**Mitigation:** Simulation-based validation using Rubin-shaped synthetic candidates; planned v2 update with real LSST data once available.

### 6.2 Cross-Survey Coverage Reconstruction

Coverage features depend on accurate per-survey pointing records. MPC Pointings DB is incomplete; fallback reconstruction has errors ~5-10%.

**Mitigation:** Sensitivity analysis; documented uncertainty in features.

### 6.3 Survey Behavior Change

Surveys change limiting magnitudes, cadences, and coverage over time. Our model assumes approximate stationarity within training period.

**Mitigation:** Include year as feature; monitor for drift in production.

### 6.4 Small Classes

Comets and artifacts are rare in training data (< 5% combined). Predictions for these classes have high uncertainty.

**Mitigation:** Collapse rare classes to "other non-NEO" for primary analysis; separately report rare-class performance with confidence intervals.

### 6.5 Space Weather Causality

Any observed correlation between space weather and discovery rate cannot be cleanly attributed to causal mechanisms. We report associations, not causes.

---

## 7. Responsible AI Assessment

### 7.1 Calibration Monitoring

Post-release, deploy calibration monitoring:
- Recompute ECE on every month's worth of new confirmed dispositions
- Alert if ECE drift exceeds 0.03 in any calendar quarter

### 7.2 Bias Monitoring

Track per-subgroup metrics quarterly:
- Per-survey precision/recall
- Per-magnitude-bin calibration
- Per-ecliptic-region accuracy

Investigate any subgroup metric that degrades > 10% relative.

### 7.3 Model Drift

Potential drift sources:
- New surveys (Rubin) changing input distribution
- New discovery algorithms at surveys
- Population dynamics (MBAs continue being discovered, shifting "background")

**Response:** Plan for v1.1 retraining once 6 months of Rubin data is available.

---

## 8. Reproducibility

- Training is deterministic given fixed seed (`seed=42`)
- Full training procedure: [TRAINING.md](./TRAINING.md)
- Training data version: pinned in `conf/model/bayesian_v1.yaml`
- Environment: Docker image tagged with model version
- Training wall time: expected ~4 hours on single GPU, ~24 hours CPU

---

## 9. How to Cite

```bibtex
@article{saks2026_neotriage,
  title = {Optimizing NEO Follow-up Resource Allocation in the LSST Era:
           A Multi-Survey Bayesian Prioritization Framework},
  author = {Saks, Kacper},
  journal = {TBD},
  year = {2026},
  note = {Model and code: \url{https://github.com/...neo-triage}}
}
```

---

## 10. Contact

- **Maintainer:** Kacper Saks
- **Issues:** GitHub repository issues
- **Security:** See [SECURITY.md](../07-security/THREAT_MODEL.md)

---

## 11. Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-04-17 | Initial specification (pre-training) |
