# Runbook: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |
| **Audience** | Operators / developers running the pipeline |

Step-by-step procedures for common operational tasks.

---

## 1. First-Time Setup

### 1.1 Prerequisites

- Python 3.12+
- Git
- ~100 GB free disk space
- (Optional) CUDA-capable GPU for faster training

### 1.2 Installation

```bash
# Clone
git clone https://github.com/.../neo-triage.git
cd neo-triage

# Create virtual environment
python3.12 -m venv .venv
source .venv/bin/activate

# Install with dev dependencies
pip install -e ".[dev]"

# Obtain NASA API key (free, instant)
# https://api.nasa.gov/ → "Generate API Key"

# Configure environment
cp .env.template .env
# Edit .env with your NASA_API_KEY

# Verify environment
neo-triage doctor
```

### 1.3 Initial Data Ingestion

```bash
# Full ingestion (~6-8 hours)
neo-triage ingest all

# Or selective (for development)
neo-triage ingest jpl       # Only JPL sources
neo-triage ingest S-01      # Only MPCORB
```

---

## 2. Routine Operations

### 2.1 Daily Development Loop

```bash
# Pull latest
git pull

# Update dependencies if needed
pip install -e ".[dev]"

# Run tests
pytest

# Run lints
ruff check .
mypy src/
```

### 2.2 Incremental Data Update

Pulls only new data since last ingestion:

```bash
# Check last ingestion times
neo-triage dataset --versions

# Incremental run
neo-triage ingest all --since=<last_success_date>
```

### 2.3 Model Retraining

```bash
# Quick train (dev mode, subset, ~10 min)
neo-triage train --quick --config=conf/model/bayesian_v1.yaml

# Full train (expected ~4h GPU / ~24h CPU)
neo-triage train --config=conf/model/bayesian_v1.yaml --gpu

# Validate against benchmarks
neo-triage evaluate --checkpoint=models/latest/
```

### 2.4 Producing Rankings

```bash
# Tonight's rankings for LCO network
neo-triage rank --network=lco --night=$(date +%Y-%m-%d)

# For an amateur 0.4m telescope
neo-triage rank \
  --network=configs/my_telescope.yaml \
  --night=2026-05-12 \
  --format=csv \
  --output=tonight.csv
```

### 2.5 Running Simulations

```bash
# Historical replay
neo-triage simulate --scenario=historical-2024 --n-nights=30

# LSST Year 1 projection
neo-triage simulate --scenario=lsst-y1 --n-nights=30 --seed=42

# Stress test
neo-triage simulate --scenario=stress-weather --n-nights=60
```

### 2.6 Paper Reproduction

```bash
# Full reproduction from scratch
neo-triage reproduce --paper-version=v1.0

# Figures only (assumes models + data exist)
neo-triage reproduce --figures-only
```

---

## 3. Common Issues & Fixes

### 3.1 NASA API Key Errors

**Symptom:**
```
ERROR: 401 Unauthorized from api.nasa.gov
```

**Fix:**
1. Check `.env` contains `NASA_API_KEY=...`
2. Verify env var is loaded: `echo $NASA_API_KEY`
3. Regenerate key at api.nasa.gov if needed
4. See [SECURITY_CONTROLS §3.1](../07-security/SECURITY_CONTROLS.md#31-nasa-api-key-rotation)

### 3.2 Ingestion Fails on MPC

**Symptom:**
```
IngestionError: Schema validation failed for S-03
```

**Fix:**
1. Check MPC service status (minorplanetcenter.net)
2. Rerun the specific source: `neo-triage ingest S-03`
3. If MPC format changed, check release notes and update parser
4. File an issue if validation needs schema update

### 3.3 Training Runs Out of Memory

**Symptom:**
```
RuntimeError: CUDA out of memory
```

**Fix options:**
- Reduce batch size: `--batch-size=16` (default 64)
- Use smaller model config: `--config=conf/model/bayesian_small.yaml`
- Switch to CPU: omit `--gpu` flag (slower but no mem limit)
- Use gradient accumulation: `--grad-accum=4`

### 3.4 Optimizer Infeasible

**Symptom:**
```
InfeasibleProblemError: No valid schedule for given constraints
```

**Causes:**
- Too few observable candidates for network capacity
- Conflicting constraints (airmass, mag, time)

**Fix:**
- Relax constraints via config
- Check observability: `neo-triage rank ... --debug-observability`
- Use greedy solver: `--solver=greedy`

### 3.5 Reproduce Fails Numerical Match

**Symptom:**
```
Reproduce: figure 3 differs from reference by 8.2% (tol: 2%)
```

**Likely causes:**
- Different random seed
- Different data version
- Floating-point non-determinism

**Fix:**
1. Check `--seed=42` is set
2. Pin data version: `--data-version=2026-04-15`
3. Check platform: paper was produced on x86_64 Linux; ARM / macOS may differ slightly
4. For small differences (< 5%), this may be acceptable — document in supplementary

---

## 4. Data Operations

### 4.1 Disk Space Management

```bash
# Check current usage
du -sh data/

# List versions per source
for d in data/raw/*/; do
  echo "=== $d ==="
  ls -la "$d"
done

# Clean up old versions (keeps latest 2)
neo-triage dataset --gc --keep-versions=2
```

### 4.2 Exporting the Released Dataset

```bash
# Prepare dataset release bundle
neo-triage dataset --export \
  --version=v1.0 \
  --output=release/neo-triage-dataset-v1.0.zip
```

### 4.3 Validating Data Integrity

```bash
# Verify all manifest checksums
neo-triage dataset --verify-integrity

# Re-ingest a corrupted source
neo-triage ingest S-05 --force
```

---

## 5. Model Operations

### 5.1 Deploying a New Model Version

```bash
# Tag the checkpoint
neo-triage model --tag=v1.1 --checkpoint=models/latest/

# Run full evaluation
neo-triage evaluate --checkpoint=models/v1.1/ --report=eval-v1.1.html

# Promote to "latest"
neo-triage model --promote=v1.1
```

### 5.2 Rollback

```bash
# List versions
neo-triage model --list

# Rollback
neo-triage model --promote=v1.0
```

### 5.3 Calibration Check

```bash
# Compute calibration on recent data
neo-triage evaluate --calibration-only \
  --data-since=2026-01-01 \
  --checkpoint=models/latest/
```

---

## 6. Release Procedures

Full process: [RELEASE_PROCESS.md](../11-governance/RELEASE_PROCESS.md). Summary:

```bash
# 1. Ensure clean main
git checkout main && git pull
make test

# 2. Bump version
# Edit pyproject.toml: version = "0.1.0" → "0.2.0"

# 3. Update changelog
# Edit CHANGELOG.md

# 4. Tag
git tag -a v0.2.0 -m "Release v0.2.0"
git push origin v0.2.0

# 5. Build & publish
python -m build
twine check dist/*
twine upload dist/*

# 6. Release GitHub artifact
gh release create v0.2.0 dist/* --notes-file RELEASE_NOTES.md
```

---

## 7. Escalation

v1 is single-maintainer; escalation = reach out to author.

For v2 community contributions:
1. GitHub issue for bugs
2. GitHub discussion for questions
3. Email for security/privacy (see [THREAT_MODEL §7](../07-security/THREAT_MODEL.md))

---

## 8. Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-04-17 | Initial runbook |
