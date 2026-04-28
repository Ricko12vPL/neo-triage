# Model Evaluation: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |

Evaluation methodology, metrics, and benchmarks. Related: [MODEL_CARD.md](./MODEL_CARD.md), [TRAINING.md](./TRAINING.md).

---

## 1. Evaluation Philosophy

Four principles:

1. **Temporal evaluation.** Train on past, predict future — simulates real deployment.
2. **Compare against real baselines.** `digest2` + Vereš et al. 2025. Not just a naive baseline.
3. **Report uncertainty.** All metrics reported with bootstrapped 95% CIs.
4. **Subgroup analysis.** Aggregate metrics hide important per-subgroup failures.

---

## 2. Evaluation Sets

### 2.1 Held-out Test Set

| Set | Date Range | Size (estimated) | Purpose |
|-----|-----------|------------------|---------|
| Validation | 2023-07 – 2023-12 | ~5K | Hyperparameter selection, calibration |
| Test | 2024-01 – 2025-12 | ~10K | Final paper metrics |
| 2024 YR4 deep-dive | Specific event | 50+ obs | Case study |
| Small-aperture subset | Observatory codes < 0.5m | Variable | Amateur user scenario |

### 2.2 Rule

Test set is **never** used for model selection, hyperparameter tuning, or calibration. Touched only for final reporting.

---

## 3. Primary Metrics

### 3.1 Classification Metrics

All computed per-class and micro/macro averaged.

| Metric | Formula | Interpretation |
|--------|---------|----------------|
| Precision | TP / (TP + FP) | Of predicted NEOs, how many truly are? |
| Recall | TP / (TP + FN) | Of real NEOs, how many did we catch? |
| F1 | Harmonic mean of P and R | Balanced |
| Matthews CC | Sklearn default | Balanced across imbalance |
| AUC-ROC | Area under ROC | Discriminative power |
| AUC-PR | Area under PR curve | Useful under imbalance |

### 3.2 Probabilistic Metrics

| Metric | Formula | Target |
|--------|---------|--------|
| ECE | Sum of |p - acc(p)| over bins | < 0.05 |
| Brier score | mean((p - y)²) | < 0.10 |
| Log loss | -mean(y log p + (1-y) log(1-p)) | compare to baseline |
| Calibration slope | regression coefficient | ≈ 1 |
| Calibration intercept | regression intercept | ≈ 0 |

### 3.3 Operational Metrics

Metrics that matter for the *use case*, not just classification quality:

| Metric | Definition | Target |
|--------|-----------|--------|
| PHA recall | Recall on hazardous subset | ≥ 99% |
| Confirmation latency | Hours to confirm real NEOs (sim) | reduce vs baseline |
| Non-NEO rejection rate at 95% NEO recall | 1 - FPR | > 85% |
| Info gain per telescope-hour | Expected bit reduction / hour | max vs baseline |

---

## 4. Baselines to Compare Against

### 4.1 `digest2` Threshold Baseline

Classify as NEO if `digest2_neo_noid >= 65`. This is current MPC practice.

### 4.2 Vereš et al. 2025 Models

Re-train their published GBM / SGD / NN on our splits for apples-to-apples comparison.

### 4.3 Ablation Baselines

Our model without specific feature families:

| Ablation | Features Removed | Purpose |
|----------|-----------------|---------|
| No F-X | Cross-survey context | Measure novel contribution |
| No F-E | Environmental | Measure space weather effect |
| No hierarchy | Flat classifier | Measure value of hierarchy |
| No prior | Uniform prior | Measure value of NEOMOD3 prior |

### 4.4 Upper Bound

Oracle with full posterior knowledge of dispositions — impossible in practice but sets upper bound on achievable performance.

---

## 5. Evaluation Protocol

### 5.1 Steps

```bash
neo-triage evaluate \
  --checkpoint=models/model-v1.0/ \
  --test-set=data/features/v=2026-04-16/test.parquet \
  --baselines=digest2,veres_gbm,veres_nn \
  --ablations=no_xsurvey,no_env,no_hierarchy \
  --bootstrap=1000 \
  --output=reports/eval-v1.0/
```

### 5.2 Output

Report contains:

- `summary.json` — headline metrics with 95% CIs
- `confusion_matrix.png`
- `reliability_diagram.png` (calibration)
- `pr_curves.png` (per class)
- `roc_curves.png` (per class)
- `subgroup_analysis.html` — per-survey, per-magnitude, per-region
- `error_analysis.html` — top misclassifications with context
- `ablation_table.csv` — each feature family's contribution

### 5.3 Statistical Significance

For every comparison claim:
- Bootstrap n=1000 on test set
- Report 95% CI for difference in metrics
- Claim significance only when CI excludes 0
- Correct for multiple comparisons (Bonferroni)

---

## 6. Subgroup Analysis

### 6.1 By Discovery Survey

Performance on candidates discovered by:
- Pan-STARRS
- ATLAS
- CSS (Mt. Lemmon, Catalina)
- ZTF
- Rubin (post-launch)
- Others

Purpose: detect if model overfits to dominant surveys.

### 6.2 By Magnitude Bin

Bins: V < 19, V 19-20, V 20-21, V 21-22, V > 22.

Purpose: performance at limiting magnitude is most important operationally.

### 6.3 By Sky Region

- Ecliptic band (|β| < 10°)
- Mid-ecliptic (10° ≤ |β| < 30°)
- Polar (|β| ≥ 30°)
- Low galactic latitude (|b| < 10°)
- High galactic latitude (|b| ≥ 10°)

Purpose: stellar confusion and MBA density vary dramatically.

### 6.4 By Observation Time

- Lunation bins (dark / grey / bright)
- Season
- Time of night

Purpose: environmental effects check.

---

## 7. Failure Mode Analysis

### 7.1 Confusion Matrix Deep-dive

For each off-diagonal cell in the confusion matrix:

- Frequency
- Representative examples (top 20)
- Common characteristics (cluster in feature space?)
- Recommendation for model / data improvement

### 7.2 Miscalibration Analysis

Where is calibration worst? (regions of feature space where predicted vs actual diverge)

### 7.3 Feature Importance

- Permutation importance on test set
- SHAP values for top-20 hardest examples
- Feature ablation drop in key metrics

---

## 8. Case Studies

Specific events reported in detail:

- **2024 YR4 (Torino 3 event):** how would our system have behaved?
- **Missed NEO recoveries:** objects that were real but went unconfirmed
- **False alarms from artifacts:** cases where digest2 was high but we caught it

These go in the paper's discussion section.

---

## 9. Scenario Evaluation (Operational Metrics)

Beyond classification: how does the system perform in realistic operational settings?

### 9.1 Scenarios

| Scenario | Description |
|----------|-------------|
| `historical-2024` | Replay 2024 with our pipeline vs digest2 |
| `lsst-y1` | Inject LSST-shaped candidates, Year 1 |
| `lsst-y5` | LSST after maturation |
| `stress-weather` | Poor weather at major sites |
| `single-site-outage` | One major follow-up site offline |

### 9.2 Scenario Metrics

Per night, per scenario:
- NEOs confirmed (count + fraction of real NEOs present)
- Hazardous NEOs confirmed
- Telescope hours on NEOs / non-NEOs / unresolved
- Mean follow-up latency
- Hazards missed (primary failure)

### 9.3 Aggregate

Over many nights, report:
- Mean improvement over baseline
- Worst-case performance (minimum over nights)
- Variance (robustness)

---

## 10. Reporting Conventions

For the paper:

- Headline table: Table 1 — our model vs baselines on primary metrics
- Figure: reliability diagram
- Figure: ROC + PR curves
- Figure: scenario metrics bar chart
- Supplementary: full ablations, subgroup analyses

For the repo:
- Every release includes `REPORT.md` with full evaluation report
- CI fails if metrics degrade >5% without explicit acknowledgment

---

## 11. What We Won't Report

Explicit avoidances:

- **Cherry-picked metrics.** Report all pre-registered metrics, even unfavorable ones.
- **Tuned-on-test results.** If we iterate on test set, we disclose it.
- **Unqualified point estimates.** Always with CIs.
- **Visual metrics that hide tails.** Don't use log scale to hide regions of poor performance.

---

## 12. Continuous Evaluation

Post-release monitoring:

- Every 30 days: recompute calibration on new confirmed dispositions
- Every 90 days: full evaluation on accumulated new data
- Drift detected → investigation → potential retrain

See [MODEL_CARD §7](./MODEL_CARD.md#7-responsible-ai-assessment).

---

## 13. Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-04-17 | Initial evaluation protocol |
