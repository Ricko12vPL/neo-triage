# Training Pipeline: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |

Training pipeline for the Bayesian classifier. Model spec: [MODEL_CARD.md](./MODEL_CARD.md). Evaluation: [EVALUATION.md](./EVALUATION.md).

---

## 1. Overview

Training produces a versioned model checkpoint from a pinned dataset version via a deterministic pipeline.

```mermaid
flowchart TB
    D[Pinned dataset version] --> F[Feature computation]
    F --> S[Train / Val / Test split]
    S --> P[Prior fitting<br/>NEOMOD3-based]
    P --> T[Hierarchical MCMC<br/>NUTS]
    T --> V[Validation evaluation]
    V --> C[Calibration fitting<br/>isotonic regression]
    C --> A[Amortization<br/>VI approximation]
    A --> CK[Checkpoint<br/>safetensors + config]
```

---

## 2. Data Pipeline

### 2.1 Training Data Source

**Primary:** Vereš et al. 2025 supplementary data (~24K labeled NEOCP candidates from 2019-2023).

**Fallback:** Reconstruction from MPC NEOCP archives + MPC designation lookups if Vereš data unavailable.

### 2.2 Splits

| Split | Time Range | Use |
|-------|-----------|-----|
| Train | 2019-01-01 – 2023-06-30 | MCMC training |
| Val | 2023-07-01 – 2023-12-31 | Hyperparameter selection, calibration |
| Test | 2024-01-01 – 2025-12-31 | Final evaluation |
| Holdout | 2026+ | Post-publication monitoring |

**Temporal (not random) splits** to simulate real-world deployment where we train on past, predict future.

### 2.3 Feature Computation

Done once at data-prep time; features cached per dataset version.

```bash
neo-triage train --prep-features \
  --data-version=v=2026-04-16 \
  --feature-set-version=1.0
```

---

## 3. Training Recipe

### 3.1 Hyperparameters

Defined declaratively in `conf/model/bayesian_v1.yaml`:

```yaml
model:
  name: bayesian_v1
  version: 1.0
  
  prior:
    source: neomod3
    mba_density_smoothing: 0.1
  
  likelihood_tracklet:
    digest2_mixture_components: 3
    magnitude_bandwidth: 0.3
  
  likelihood_cross_survey:
    coverage_window_hours: 48
    survey_list: [ATLAS, CSS, PanSTARRS, ZTF, Rubin]
  
  likelihood_environmental:
    include_space_weather: true
    lunation_basis_terms: 5

inference:
  algorithm: nuts
  chains: 4
  warmup: 2000
  samples: 2000
  thinning: 1
  target_accept: 0.95

serving:
  amortization: variational
  vi_iters: 50000
  vi_learning_rate: 1e-3

calibration:
  method: isotonic
  cv_folds: 5

training:
  seed: 42
  data_version: v=2026-04-16
  feature_set_version: 1.0
```

### 3.2 Invocation

```bash
# Full training
neo-triage train --config=conf/model/bayesian_v1.yaml --gpu

# Quick dev mode (subset, fewer iterations)
neo-triage train --config=conf/model/bayesian_v1.yaml --quick

# Continue from checkpoint (if training crashed)
neo-triage train --config=conf/model/bayesian_v1.yaml --resume=checkpoints/latest/
```

### 3.3 Expected Runtime

| Stage | GPU (A100/H100) | CPU (16 cores) |
|-------|-----------------|----------------|
| Feature prep | ~10 min | ~20 min |
| Prior fitting | ~5 min | ~5 min |
| MCMC training | ~2h | ~12h |
| Amortization VI | ~1h | ~6h |
| Calibration | ~5 min | ~5 min |
| **Total** | **~3-4h** | **~18-24h** |

### 3.4 Resource Requirements

- RAM: 16 GB minimum, 32 GB recommended
- GPU memory (if GPU): 16 GB sufficient
- Disk: 50 GB for data + checkpoints

---

## 4. Training Steps

### 4.1 Prior Fitting

Fit `P(class | sky_position, H_estimate)` using:

**NEO prior:**
- Sample 1M synthetic NEOs from NEOMOD3
- Compute apparent-magnitude distribution per orbit class
- Smooth with KDE on (ecliptic_latitude, V_magnitude) grid

**MBA prior:**
- Query MPCORB for known MBAs
- Compute density per (ecliptic_latitude, V_magnitude) grid
- Account for completeness (more complete at brighter H)

**Comet/Artifact priors:**
- Use static rates from historical NEOCP base rates (broad priors)

### 4.2 Likelihood Fitting (MCMC)

Hierarchical NUTS over all three likelihood families jointly:

```python
def model(features, labels):
    # Hyperpriors
    alpha_tracklet = numpyro.sample("alpha_t", dist.Normal(0, 1).expand([n_classes, n_features_t]))
    alpha_xsurvey = numpyro.sample("alpha_x", dist.Normal(0, 1).expand([n_classes, n_features_x]))
    # ...
    
    # Per-example likelihood
    with numpyro.plate("candidates", len(features)):
        class_logits = (
            prior_logits(features)
            + tracklet_log_likelihood(features, alpha_tracklet)
            + xsurvey_log_likelihood(features, alpha_xsurvey)
            + env_log_likelihood(features, ...)
        )
        numpyro.sample("class", dist.Categorical(logits=class_logits), obs=labels)
```

**Convergence checks:**
- R-hat < 1.01 for all parameters
- Effective sample size > 400 per chain
- No divergences (if > 0, reduce step size or reparameterize)

### 4.3 Validation

On validation set:
- Point predictions at MAP threshold
- Posterior quantiles
- Calibration metrics (ECE, Brier, reliability diagram)

Gate: proceed to amortization only if:
- NEO recall ≥ 0.93
- Non-NEO rejection ≥ 0.80
- ECE ≤ 0.08

If gate fails: investigate, adjust config, retrain.

### 4.4 Calibration

Isotonic regression on validation set maps raw posterior probabilities to calibrated probabilities.

```python
from sklearn.isotonic import IsotonicRegression

calibrator = IsotonicRegression(out_of_bounds='clip')
calibrator.fit(raw_probs_val, y_val)
calibrated_probs = calibrator.transform(raw_probs_test)
```

### 4.5 Amortization

Train a variational posterior approximator:

```python
class AmortizedPosterior(nn.Module):
    """Maps features → approximate posterior over classes."""
    def __init__(self):
        # MLP with 3 layers, ReLU, output softmax over classes
        ...
    
    def forward(self, features):
        return self.mlp(features)
```

Trained by KL-divergence to MCMC posterior samples.

Gate: serving-time prediction must match full MCMC posterior to within:
- KL ≤ 0.05
- Probability difference ≤ 0.02 on held-out examples

---

## 5. Outputs

Training produces, in `models/model-v<version>/`:

```
models/model-v1.0/
├── MANIFEST.json              # Lineage + config + metrics
├── checkpoint.safetensors     # VI-amortized posterior weights
├── mcmc_samples.parquet       # (optional) Full MCMC chain
├── calibrator.json            # Isotonic regression params
├── prior_tables.parquet       # Pre-computed prior lookups
├── feature_schema.json        # Feature names + dtypes
├── config.yaml                # Full training config used
├── MODEL_CARD.md              # Snapshot of model card
└── training_log.jsonl         # Full training event log
```

---

## 6. Reproducibility

### 6.1 Determinism

- All PRNGs seeded from master `seed` in config
- JAX `PRNGKey` derivation deterministic
- Polars operations deterministic given sorted input
- Training is deterministic on identical hardware

### 6.2 Cross-Machine Differences

Small numerical differences expected between:
- x86 vs ARM
- Different CUDA versions
- Different numpy/BLAS versions

Acceptable tolerance: 0.5% on headline metrics. Larger differences indicate environment issue.

### 6.3 Reproduction Command

Complete reproduction:

```bash
# Pull specific model version
git checkout model-v1.0

# Restore pinned environment
pip install -r requirements.txt

# Re-ingest pinned data (expensive!)
neo-triage ingest all --data-version=v=2026-04-16

# Re-train
neo-triage train --config=conf/model/bayesian_v1.yaml --seed=42

# Verify against reference
neo-triage evaluate --checkpoint=models/latest/ \
  --reference=reference/model-v1.0-metrics.json
```

Expected to match reference metrics within 0.5%.

---

## 7. Monitoring During Training

Logged to `training_log.jsonl` + stderr:

- Per-MCMC-step: log-likelihood, acceptance rate, divergences
- Per-chain: R-hat, ESS
- Validation metrics at configured checkpoints
- Runtime + memory

Failures alerted loudly:
- NaN in loss
- Diverging chains (> 10% divergent transitions)
- Validation gate failed
- OOM

---

## 8. Anti-Patterns to Avoid

- **Leaking test data into training.** Enforced via temporal split.
- **Over-tuning on validation.** Use held-out test only for final evaluation.
- **Silent retraining without version bump.** Every retraining produces a new tagged model version.
- **Evaluating on training data.** Always held-out metrics for reporting.

---

## 9. Pipeline Tests

See [TEST_STRATEGY.md](../09-testing/TEST_STRATEGY.md). Training-specific:

- Unit test: each likelihood component's log-prob is correct on toy examples
- Integration test: quick-mode training converges on fixture data
- Regression test: metrics on fixture match reference (nightly CI)

---

## 10. Failure Modes & Recovery

| Failure | Symptom | Recovery |
|---------|---------|----------|
| NUTS diverges | R-hat > 1.1 | Reduce step size; reparameterize; check prior sensible |
| OOM | CUDA error | Reduce batch size; use CPU; use gradient accumulation |
| Validation gate fails | ECE > 0.08 | Investigate calibration layer; feature engineering |
| Amortization fails to match MCMC | KL > 0.05 | Increase VI iters; deeper network; check features |
| Training produces NaN | Loss → NaN | Gradient clipping; check data for outliers |

---

## 11. Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-04-17 | Initial training pipeline |
