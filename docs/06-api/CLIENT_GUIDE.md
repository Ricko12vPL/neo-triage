# Client Integration Guide: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |
| **Audience** | Integrators, follow-up observers, researchers consuming the API |

Practical guide for integrating `neo-triage` into your workflow. For full API spec: [API_SPEC.md](./API_SPEC.md).

---

## 1. Installation

### 1.1 From PyPI (Recommended)

```bash
pip install neo-triage
```

### 1.2 From Source

```bash
git clone https://github.com/.../neo-triage.git
cd neo-triage
pip install -e .
```

### 1.3 Docker

```bash
docker pull ghcr.io/.../neo-triage:latest
docker run --rm -it -v $(pwd)/data:/data ghcr.io/.../neo-triage:latest doctor
```

### 1.4 Requirements

- Python 3.12+
- ~20 GB free disk space for data
- (Optional) NASA API key for live data ingestion

### 1.5 Verifying Install

```bash
neo-triage --version
# neo-triage 1.0.0

neo-triage doctor
# All checks pass ✓
```

---

## 2. Getting Started

### 2.1 Download a Released Dataset + Model

Pretrained model + curated dataset available on Zenodo:

```bash
neo-triage download --model=v1.0 --dataset=v1.0
```

This populates:
- `data/` with the curated dataset
- `models/` with pretrained checkpoints

Total download: ~5 GB. Time: ~30 min on 100 Mbps connection.

### 2.2 First Ranking

```python
import neo_triage as nt
from datetime import date

# Load model and data
clf = nt.Classifier.from_pretrained("v1.0")
data = nt.Dataset.load()

# Grab tonight's candidates
candidates = data.neocp_candidates_tonight()

# Classify
predictions = clf.predict(candidates)

# Optimize for LCO network
opt = nt.Optimizer(network=nt.networks.LCO)
schedule = opt.allocate(candidates, predictions, night=date.today())

print(schedule.summary())
```

### 2.3 First CLI Usage

```bash
# Tonight's rankings for LCO
neo-triage rank --network=lco --night=$(date +%Y-%m-%d) --format=table

# Output to CSV
neo-triage rank --network=lco --night=2026-05-12 --output=tonight.csv
```

---

## 3. Common Use Cases

### 3.1 Use Case: Follow-up Observer

**Scenario:** You operate a small network of 2-3 telescopes. You want nightly rankings tailored to your equipment.

```python
import neo_triage as nt

# Define your network
my_network = nt.TelescopeNetwork(
    name="my-network",
    telescopes=[
        nt.Telescope(
            code="MY1",
            name="My 1m telescope",
            site_latitude=34.5,
            site_longitude=-118.0,
            aperture_m=1.0,
            limiting_magnitude_v=21.5,
            time_budget_hours_per_night=4.0,
        ),
        # ...
    ],
)

# Rank
clf = nt.Classifier.from_pretrained("v1.0")
opt = nt.Optimizer(network=my_network)

candidates = data.neocp_candidates_tonight()
schedule = opt.allocate(
    candidates, clf.predict(candidates),
    night=date.today(),
)

# Iterate through tonight's schedule
for telescope, obs_list in schedule.by_telescope.items():
    print(f"\n=== {telescope} ===")
    for obs in obs_list[:10]:  # top 10
        print(f"{obs.candidate_trksub}: P(NEO)={obs.prob_neo:.2f} "
              f"V={obs.expected_magnitude:.1f} "
              f"at {obs.start_time.strftime('%H:%M UT')}")
        print(f"  Rationale: {obs.rationale}")
```

### 3.2 Use Case: Amateur Observer

**Scenario:** You have a 0.4m SCT and want to contribute without duplicating professionals.

```python
import neo_triage as nt

my_scope = nt.Telescope(
    code="AMA",
    name="Backyard 0.4m",
    site_latitude=40.0,
    site_longitude=-4.0,
    aperture_m=0.4,
    limiting_magnitude_v=19.5,  # Realistic for backyard
    time_budget_hours_per_night=2.5,
)

# Get candidates observable with your equipment
ranked = opt.rank_per_station(
    candidates, predictions,
    station=my_scope,
    time=datetime.now(tz=UTC),
)

# Filter to ones where amateur contribution adds most value
# (not yet observed by large pros tonight)
amateur_targets = ranked.filter(
    expected_magnitude_lt=19.0,
    not_recently_observed_by="professional_network",
)
print(amateur_targets.head(10))
```

### 3.3 Use Case: Researcher

**Scenario:** You want to use the curated dataset for your own analysis.

```python
import neo_triage as nt
import polars as pl

# Load dataset
data = nt.Dataset.load()

# Historical NEOCP candidates with all context
historical = (
    data.neocp_candidates
    .filter(pl.col("submit_datetime").dt.year() == 2024)
    .join(data.features, on="trksub")
    .collect()
)

# Your analysis
print(f"Loaded {len(historical)} candidates from 2024")
print(historical.group_by("disposition").count())
```

### 3.4 Use Case: Peer Reviewer

**Scenario:** You're reviewing the paper and want to verify Figure 3.

```bash
# Clone
git clone https://github.com/.../neo-triage.git
cd neo-triage

# Check out the tagged release
git checkout v1.0

# Install
pip install -e .

# Reproduce figure 3
neo-triage reproduce --figures-only --figure=3
# → paper/figures/figure3.pdf
```

Expected reproduction time: ~10 min (figures-only mode).

Full reproduction from scratch: ~48h on CPU or ~8h on GPU.

---

## 4. Configuration

### 4.1 Network Configuration

Define networks in YAML:

```yaml
# conf/my_network.yaml
name: my-network
telescopes:
  - code: MY1
    name: Primary 1m
    site_latitude: 34.5
    site_longitude: -118.0
    aperture_m: 1.0
    limiting_magnitude_v: 21.5
    time_budget_hours_per_night: 4.0
    filters: [V, r]
  - code: MY2
    ...
```

Use in CLI:
```bash
neo-triage rank --network=conf/my_network.yaml --night=2026-05-12
```

### 4.2 Objective Customization

Override optimization objective:

```python
opt = nt.Optimizer(
    network=my_network,
    objective="hazard_weighted",  # or "info_gain", "custom"
    hazard_weight_multiplier=5.0,  # Upweight PHA candidates
)
```

### 4.3 Performance Tuning

For large networks:

```python
opt = nt.Optimizer(
    network=my_network,
    solver="greedy",  # Skip exact ILP
    time_budget_seconds=30,  # Hard cap
)
```

---

## 5. Integrating with Existing Workflows

### 5.1 With Your Own Target Management System

Export schedule as JSON; ingest into your scheduler:

```python
schedule = opt.allocate(...)
schedule.to_json("tonight.json")

# Or programmatically
for telescope, obs_list in schedule.by_telescope.items():
    for obs in obs_list:
        my_scheduler.add_target(
            name=obs.candidate_trksub,
            ra=obs.ra_deg,
            dec=obs.dec_deg,
            exposure_s=obs.recommended_exposure_s,
            priority=1000 - obs.rank,  # Higher rank = lower priority num
            metadata={"neo_triage_rationale": obs.rationale},
        )
```

### 5.2 With NEOExchange (LCO)

**Planned integration in v1.1.** Placeholder:

```python
# (Future) Direct NEOExchange submission
from neo_triage.integrations import neoexchange

neoexchange.submit_schedule(
    schedule=schedule,
    api_token=os.environ["NEOEXCHANGE_TOKEN"],
)
```

### 5.3 With NEOfixer / Scout

We consume their outputs as features. If you want to use them alongside our rankings manually:

```python
# Get our ranking
our_top = ranked.head(20)

# Cross-check with NEOfixer
neofixer_top = fetch_neofixer_rankings(...)

# Targets both rank highly: high confidence
joint_top = set(our_top.trksub) & set(neofixer_top.trksub)
print(f"Agreed targets: {len(joint_top)}")

# Our unique signal: upweight
our_unique = set(our_top.trksub) - set(neofixer_top.trksub)
print(f"Our unique picks: {len(our_unique)}")
```

---

## 6. Understanding Output

### 6.1 What Each Field Means

```json
{
  "candidate_trksub": "P21abCx",
  "prob_neo": 0.72,
  "prob_neo_ci_90": [0.58, 0.85],
  "prob_pha": 0.12,
  "rationale": "High P(NEO); last covered by ATLAS 6h ago to V=19.7"
}
```

- `prob_neo` — calibrated posterior probability
- `prob_neo_ci_90` — 90% credible interval; wide interval = uncertain
- `prob_pha` — probability of being hazardous
- `rationale` — top driving factors

### 6.2 When to Trust the Model

Model is most reliable when:
- Features fall within training distribution (check via feature range)
- Candidates similar to historical NEOCP entries
- Cross-survey context features are well-populated

Model is less reliable when:
- Candidates at extreme magnitudes (V < 18 or V > 23)
- Unusual sky regions (high galactic latitude, near celestial poles)
- Novel survey (Rubin-era — extrapolated)
- Wide credible intervals (obviously)

### 6.3 When To Override

The ranking is advisory. Override when:
- You have additional information (e.g., you saw it get faster in your last visit)
- Operational constraints (weather, mechanical issues)
- Scientific opportunity (spectroscopy opportunity)

Document your overrides — they're valuable feedback.

---

## 7. Feedback

### 7.1 Issues

- GitHub Issues for bugs, feature requests
- GitHub Discussions for usage questions
- Email for sensitive issues

### 7.2 Telemetry

**No telemetry by default.** `neo-triage` does not phone home.

Optional opt-in: send anonymized metrics about what rankings you used (useful for our research). Never on by default.

### 7.3 Citing

If `neo-triage` helped you, please cite:

```bibtex
@article{saks2026_neotriage,
  title = {...},
  author = {Saks, Kacper},
  year = {2026},
  journal = {...},
}
```

---

## 8. Upgrading

### 8.1 To a New Code Version

```bash
pip install --upgrade neo-triage
```

Check [CHANGELOG](https://github.com/.../blob/main/CHANGELOG.md) for breaking changes.

### 8.2 To a New Model Version

Models and code are independently versioned. You may stay on code v1.0 while upgrading to model v1.1:

```python
clf = nt.Classifier.from_pretrained("model-v1.1")
```

Compatibility matrix: [RELEASE_PROCESS §8.4](../11-governance/RELEASE_PROCESS.md#84-code-compatibility).

---

## 9. Troubleshooting

| Problem | Cause | Fix |
|---------|-------|-----|
| `ModelNotFoundError` | Model not downloaded | `neo-triage download --model=v1.0` |
| `FeatureMissingError` | Stale data | Re-run `neo-triage ingest all` |
| `InfeasibleProblemError` | Over-constrained network | Relax filters or use `--solver=greedy` |
| Slow inference | Running on CPU | Use GPU: `neo-triage rank --gpu` |
| Installation fails | Python version < 3.12 | Upgrade Python |

Full troubleshooting: [RUNBOOK §3](../08-operations/RUNBOOK.md#3-common-issues--fixes).

---

## 10. Advanced Topics

### 10.1 Custom Objectives

Provide a callable:

```python
def my_objective(candidate, posterior, observatory, time):
    # Your logic
    return expected_value

opt = nt.Optimizer(network=my_network, objective=my_objective)
```

### 10.2 Custom Observability Constraints

```python
opt = nt.Optimizer(
    network=my_network,
    constraints=nt.ObservabilityConstraints(
        max_airmass=2.0,           # Default 2.5
        min_solar_elongation=45,   # Default 30
        min_lunar_distance=30,     # Default 20
        custom_checks=[my_check],
    ),
)
```

### 10.3 Accessing Raw MCMC

For research use:

```python
clf = nt.Classifier.from_pretrained("v1.0", load_mcmc=True)
samples = clf.predict_mcmc(candidates)  # Full posterior samples
```

Expensive; use sparingly.

---

## 11. Contact

- Docs: [repo](https://github.com/.../neo-triage)
- Issues: GitHub Issues
- Community: GitHub Discussions

---

## 12. Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-04-17 | Initial integration guide |
