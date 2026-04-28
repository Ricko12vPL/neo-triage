# Responsible AI: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |

Responsible AI considerations for a scientific classifier. Adapted from Google's and Microsoft's Responsible AI frameworks for a research project.

---

## 1. Scope Clarification

This is a **scientific classifier for astronomical objects**, not an AI system affecting humans. Many traditional RAI concerns (fairness across demographic groups, algorithmic employment decisions, etc.) do not apply directly.

However, the following RAI principles are still relevant:

- **Safety:** False negatives on hazardous objects are a genuine safety concern
- **Transparency:** Users need to understand model outputs and limitations
- **Uncertainty:** Calibrated probabilities are critical for downstream decisions
- **Reproducibility:** Scientific integrity requires full transparency
- **Accountability:** Clear responsibility for model outputs

---

## 2. Safety Considerations

### 2.1 False Negatives Are the Failure Mode That Matters

The system is advisory for follow-up observation prioritization. The most consequential error mode:

- **False negative on a hazardous object** → deprioritized → less follow-up → uncertain orbit → delayed warning

Mitigations:
- PHA recall floor: ≥ 99% (hard requirement, [MODEL_CARD §4.1](./MODEL_CARD.md#41-metrics))
- Safety bias in the ranking objective: hazardous candidates weighted up
- Uncertainty-aware ranking: high-uncertainty candidates get observation priority independent of MAP class
- Human in the loop: observers review rankings, do not blindly execute
- PHA subset evaluated separately in every release

### 2.2 Not Autonomous

The system:
- Does not operate telescopes
- Does not submit observations to MPC
- Does not trigger alerts or warnings
- Does not communicate with the public

It produces rankings for humans to consider. Humans are always in the decision loop.

### 2.3 Complementary, Not Replacement

The system complements (does not replace):
- `digest2` (MPC's scorer)
- Scout (JPL's hazard assessment)
- Sentry (JPL's risk table)
- Human expertise

Operators use our rankings alongside these other signals.

---

## 3. Transparency

### 3.1 Explainability

Every prediction includes:
- Class probabilities with credible intervals
- Top-5 feature contributions (SHAP-based)
- Human-readable rationale string
- Model version + data version used

### 3.2 Model Card

Full [MODEL_CARD.md](./MODEL_CARD.md) available publicly.

### 3.3 Method Documentation

Methods fully described in:
- Published paper
- TDD + this docs
- Code repository

No obfuscation. No proprietary black boxes.

### 3.4 Limitations Disclosed

[MODEL_CARD §6](./MODEL_CARD.md#6-known-limitations) lists known limitations. Cited prominently in the paper's discussion.

---

## 4. Uncertainty Quantification

### 4.1 Full Posterior

The model produces a posterior distribution, not just a point estimate. Downstream systems consume the full posterior for expected-information-gain calculations.

### 4.2 Calibration

[MODEL_CARD §4.1](./MODEL_CARD.md#41-metrics): ECE ≤ 0.05.

This means: when the model predicts 70% probability, actual frequency is within ±5% of 70%.

Monitored quarterly via rolling ECE computation.

### 4.3 Out-of-Distribution Detection

Serving-time check: feature vectors far from training distribution trigger high-uncertainty flag. Downstream displays this prominently.

### 4.4 Honest Reporting

The README notes:
- Model was trained on pre-LSST data
- LSST-era performance is projected, not observed
- Paper claims include this qualifier explicitly

---

## 5. Fairness (Scientific Context)

### 5.1 Not Applicable in the Usual Sense

We classify asteroids. No protected demographic attributes, no individuals.

### 5.2 Applicable: Observatory Fairness

**Question:** Does the model implicitly favor candidates from certain observatories or surveys?

**Analysis:**
- Training data mix reflects operational survey activity (CSS, ATLAS, Pan-STARRS, ZTF dominant)
- Model may learn observatory-specific idiosyncrasies
- Could systematically under-prioritize candidates from smaller/newer observatories

**Mitigations:**
- Per-survey performance reported ([EVALUATION §6.1](./EVALUATION.md#61-by-discovery-survey))
- Feature importance analysis checks for over-reliance on observatory codes
- Paper acknowledges this explicitly

### 5.3 Applicable: Small-Aperture Observer Fairness

**Question:** Are amateur observers served equitably?

**Analysis:**
- Rankings include observability-aware components (per-telescope magnitude limits)
- Separate evaluation on "accessible to small aperture" subset
- Amateur user persona drove feature design (US-3 in PRD)

---

## 6. Accountability

### 6.1 Author Accountability

The project author is singularly accountable for:
- Methodological correctness
- Errors in published artifacts
- Responding to discovered issues

See [INCIDENT_RESPONSE.md](../08-operations/INCIDENT_RESPONSE.md) for error correction procedures.

### 6.2 Peer Review

Publishing through PSJ/A&A peer review adds external scrutiny. Reviewer feedback is addressed transparently; arXiv v2+ documents changes.

### 6.3 Reproducibility as Accountability

Every claim in the paper is reproducible from public data and released code. This lets anyone verify or falsify our claims.

---

## 7. Data Ethics

### 7.1 Data Origin

All data is from public sources with explicit open access terms:
- MPC data: publicly available, intended for reuse
- JPL data: public scientific data
- NASA DONKI: public API with NASA acknowledgment
- NEOWISE PDS: public archive

No scraping of private data. No unauthorized data use.

### 7.2 Data Attribution

All data sources cited in the paper. Zenodo dataset release acknowledges upstream sources.

### 7.3 Observer Attribution

Observer names in MPC obs80 format are preserved in our dataset. Our derived analyses use aggregate stats, not individual observer profiling. See [PRIVACY.md](../07-security/PRIVACY.md).

---

## 8. Environmental Impact

### 8.1 Training Compute

Estimated total training cost for the paper: ≤ 100 GPU-hours across all experiments. This is:
- Orders of magnitude less than a typical LLM training run
- Comparable to a handful of astronomical data reductions
- Minor in the context of the computational cost of running a telescope

We aim to minimize unnecessary retraining. Reported training cost in the paper.

### 8.2 Inference Compute

Per-prediction cost: sub-millisecond for amortized VI path. Negligible operational footprint.

### 8.3 Cloud vs Local

Preference: local workstation where possible. Cloud bursts only when local is inadequate. Reports total cloud compute used.

---

## 9. Dual-Use Considerations

Planetary defense is by nature protective. We could not identify any dual-use concerns:

- Can the system be used to harm? No obvious mechanism.
- Can it be weaponized? No.
- Can it be used for surveillance? No (only tracks asteroids).
- Can it be misused to mislead? Hypothetically, if someone published adversarially crafted rankings — but the methodology is published and any bad actor would be easily detected.

Formal dual-use assessment: **low concern**.

---

## 10. Risks from Deployment

### 10.1 Over-reliance

**Risk:** Operators over-rely on rankings, stop exercising independent judgment.

**Mitigation:**
- Documentation emphasizes advisory role
- Uncertainty quantification visible prominently
- Rationale strings encourage interpretation

### 10.2 False Confidence

**Risk:** High model confidence (low posterior entropy) wrongly equated with certainty.

**Mitigation:**
- Calibration is monitored
- OOD detection flags "don't trust" cases
- Paper explicitly distinguishes confidence from correctness

### 10.3 Adversarial Inputs

**Risk:** Someone submits fake observations designed to manipulate our predictions.

**Mitigation:**
- Upstream (MPC) vets submissions
- Our model is robust to small adversarial fractions (Bayesian regularization)
- Data quality checks detect anomalies

See [THREAT_MODEL T-1](../07-security/THREAT_MODEL.md#52-tampering).

---

## 11. Ongoing Monitoring

See [MODEL_CARD §7](./MODEL_CARD.md#7-responsible-ai-assessment) for concrete monitoring plans:

- Calibration drift (quarterly)
- Subgroup bias (quarterly)
- Distribution drift (ongoing)
- Incident response (continuous)

---

## 12. Who To Contact

For RAI concerns:
- Author: see repo contact
- For systemic concerns: file GitHub issue tagged `rai`

---

## 13. References

- Mitchell, M., et al. (2019). "Model Cards for Model Reporting."
- Raji, I. D., et al. (2020). "Closing the AI Accountability Gap." (framework inspiration)
- NASA PDCO safety communications

---

## 14. Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-04-17 | Initial RAI assessment |
