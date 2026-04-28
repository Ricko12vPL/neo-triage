# Monitoring & Observability: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |

Specification of logs, metrics, and traces produced by `neo-triage`. SLOs are in [SLO.md](./SLO.md).

---

## 1. Observability Philosophy

Three pillars:

1. **Logs** — structured events for debugging
2. **Metrics** — numerical time-series for SLOs and dashboards
3. **Traces** — per-operation context propagation

v1 emphasizes **logs** (primary) and **metrics** (for SLO evaluation). Distributed tracing is v2+.

---

## 2. Logging

### 2.1 Format

All logs are JSON lines on stderr:

```json
{
  "timestamp": "2026-04-17T14:32:15.123Z",
  "level": "INFO",
  "logger": "neo_triage.ingestion.jpl.sbdb_query",
  "run_id": "ing_2026-04-17_abc123",
  "source_id": "S-05",
  "message": "Fetched batch of NEOs",
  "record_count": 50000,
  "duration_ms": 2847
}
```

### 2.2 Levels

| Level | When to use |
|-------|-------------|
| DEBUG | Verbose per-record detail; disabled by default |
| INFO | Normal operations: starts, completions, milestones |
| WARNING | Degraded operation; fallback triggered; data quality flags |
| ERROR | Operation failed but process continues |
| CRITICAL | Process cannot continue |

### 2.3 Required Fields

Every log MUST include:
- `timestamp` (ISO 8601 UTC)
- `level`
- `logger` (Python module path)
- `message`

Logs SHOULD include when applicable:
- `run_id` — correlates all logs for one logical run
- `source_id` — for ingestion logs
- `model_version` — for inference logs
- `git_commit` — for reproducibility

### 2.4 What to Log

**Always:**
- Start and end of every pipeline stage
- Errors with full context (stack trace, input shape, config)
- Validation results (pass/fail + details)
- External API calls (URL, status code, duration)

**Never:**
- Secrets (API keys, passwords)
- Raw response bodies (may be huge)
- PII (none expected, but defensive)

### 2.5 Implementation

Python `structlog` + `logging`:

```python
import structlog

logger = structlog.get_logger(__name__)
logger.info("ingestion_batch_fetched",
    source_id="S-05",
    record_count=50000,
    duration_ms=2847,
)
```

Configured in `neo_triage/logging_config.py`.

### 2.6 Log Storage

- **Development:** stderr → terminal
- **Batch jobs:** stderr → file redirect (`run.log`)
- **CI:** captured by GitHub Actions log viewer
- **v2 operational:** structured collection (Loki/CloudWatch/Grafana)

---

## 3. Metrics

### 3.1 Metric Taxonomy

Naming: `<component>_<unit>_<aggregation>` with Prometheus conventions.

### 3.2 Metric Catalog

#### Ingestion Metrics

| Metric | Type | Labels | Description |
|--------|------|--------|-------------|
| `ingestion_runs_total` | counter | `source`, `status` | Ingestion runs completed |
| `ingestion_records_total` | counter | `source`, `table` | Records ingested |
| `ingestion_duration_seconds` | histogram | `source` | Duration per ingestion |
| `ingestion_validation_failures_total` | counter | `source`, `rule` | Validation violations |
| `ingestion_bytes_transferred_total` | counter | `source` | Bytes from external |

#### Inference Metrics

| Metric | Type | Labels | Description |
|--------|------|--------|-------------|
| `classifier_predictions_total` | counter | `model_version` | Predictions made |
| `classifier_prediction_duration_seconds` | histogram | `model_version` | Per-prediction latency |
| `classifier_posterior_entropy_bits` | histogram | `model_version` | Per-prediction uncertainty |
| `classifier_errors_total` | counter | `model_version`, `error_type` | Exceptions |
| `classifier_ece` | gauge | `model_version`, `eval_set` | Expected Calibration Error |

#### Optimizer Metrics

| Metric | Type | Labels | Description |
|--------|------|--------|-------------|
| `optimizer_solves_total` | counter | `solver`, `status` | Optimizer runs |
| `optimizer_solve_duration_seconds` | histogram | `solver` | Solve duration |
| `optimizer_solution_quality` | gauge | — | Greedy / ILP ratio |
| `optimizer_scheduled_observations_total` | counter | `network` | Obs scheduled |

#### Simulator Metrics

| Metric | Type | Labels | Description |
|--------|------|--------|-------------|
| `simulator_nights_total` | counter | `scenario` | Simulated nights |
| `simulator_neos_confirmed_total` | counter | `scenario` | NEOs confirmed |
| `simulator_hazards_missed_total` | counter | `scenario` | PHA missed |
| `simulator_telescope_hours_total` | counter | `scenario`, `outcome` | Time spent |

### 3.3 Implementation

v1: metrics emitted as `logger.info("metric", name=..., value=...)` and aggregated post-hoc.

v2: Prometheus client library with `/metrics` endpoint (if service deployment).

### 3.4 Dashboards

**v1 (file-based):** `make metrics-report` produces `reports/metrics.html` from log aggregation.

**v2 (operational):** Grafana dashboards:
- Overview: SLO burn-down
- Ingestion: per-source health
- Inference: latency + calibration
- Optimizer: solve quality
- Scenarios: simulation results

---

## 4. Tracing (v2+)

v1 emits `run_id` as a correlation ID through logs. Full OpenTelemetry tracing is v2+ scope.

For v2, proposed spans:
- `ingestion.{source}.fetch`
- `ingestion.{source}.parse`
- `ingestion.{source}.validate`
- `ingestion.{source}.write`
- `inference.predict`
- `optimizer.solve`

---

## 5. Alerts

See [SLO.md §4.3](./SLO.md#43-alerting).

v1 has only **quality alerts** (log-level), no paged alerts:

| Alert | Condition | Severity | Action |
|-------|-----------|----------|--------|
| Ingestion validation failed | any source | Warning | Investigate in logs |
| ECE drift > 0.03 | vs previous eval | Warning | Retrain or investigate |
| CI failed on main | any commit | High | Fix immediately |
| Reproduce pipeline failed | any release | Critical | Block release |

---

## 6. What's NOT Monitored

Explicit non-goals for v1:

- Real-time user-traffic metrics (no service yet)
- Business metrics (no customers)
- Infrastructure metrics (OS/disk handled by OS/cloud tools)

---

## 7. Instrumentation Checklist

For any new component:

- [ ] Start/completion log at INFO
- [ ] Counters for operations (total, by outcome)
- [ ] Histogram for duration
- [ ] Error logs with full context
- [ ] Correlation ID propagation
- [ ] Metric emission
- [ ] Documentation in this file
