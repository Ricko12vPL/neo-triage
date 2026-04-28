# Service Level Objectives: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |
| **Scope** | Research software SLOs; not customer-facing |

This document defines SLIs/SLOs for `neo-triage`. v1 does not have an external SLA (no customers); these are internal quality targets.

---

## 1. Service Taxonomy

### 1.1 Components with SLOs

| Component | Criticality | User-facing? |
|-----------|-------------|--------------|
| Ingestion pipeline | High | No (internal) |
| Classifier (training) | High | No (batch) |
| Classifier (inference) | High | Yes (API consumers) |
| Optimizer | High | Yes |
| Simulator | Medium | Yes (researchers) |
| CLI | Medium | Yes |
| Paper reproducibility | Critical | Yes (reviewers) |

### 1.2 User Journeys

| Journey | Description | Critical Path |
|---------|-------------|---------------|
| UJ-1: Reviewer reproduces paper | From fresh clone → all figures regenerated | Code, data, model |
| UJ-2: Observer ranks candidates | Load classifier → predict → optimize → output | Inference, optimizer |
| UJ-3: Researcher simulates scenario | Load classifier → simulator → metrics | Inference, simulator |
| UJ-4: Data refresh | Incremental ingestion run completes | Ingestion |

---

## 2. Service Level Indicators (SLIs)

### 2.1 Ingestion SLIs

| SLI | Measurement | Unit |
|-----|-------------|------|
| `ingestion_success_rate` | Fraction of ingestion runs completing all sources | % |
| `ingestion_per_source_duration_p95` | 95th percentile duration per source | seconds |
| `ingestion_data_quality_pass_rate` | Fraction of runs passing all validation checks | % |
| `ingestion_freshness` | Time since most recent successful ingestion | hours |

### 2.2 Inference SLIs

| SLI | Measurement | Unit |
|-----|-------------|------|
| `inference_latency_p95` | 95th percentile prediction latency | ms |
| `inference_latency_p99` | 99th percentile prediction latency | ms |
| `inference_calibration_ece` | Expected Calibration Error on rolling holdout | — |
| `inference_error_rate` | Fraction of predictions raising exceptions | % |

### 2.3 Optimizer SLIs

| SLI | Measurement | Unit |
|-----|-------------|------|
| `optimizer_solve_latency_p95` | 95th percentile solve time | s |
| `optimizer_solution_quality` | Ratio of greedy solution to ILP optimum | — |
| `optimizer_infeasibility_rate` | Fraction of problems with no feasible solution | % |

### 2.4 Reproducibility SLIs

| SLI | Measurement | Unit |
|-----|-------------|------|
| `reproduce_success_rate` | `make reproduce` completes end-to-end | % |
| `reproduce_numerical_match` | Key figures within tolerance vs reference | % |
| `reproduce_wall_time` | End-to-end duration | hours |

### 2.5 Code Health SLIs

| SLI | Measurement | Unit |
|-----|-------------|------|
| `ci_pass_rate` | Fraction of main-branch CI runs passing | % |
| `test_coverage` | Line coverage of unit tests | % |
| `lint_pass_rate` | Fraction of PRs passing ruff/mypy | % |

---

## 3. Service Level Objectives (SLOs)

### 3.1 SLO Table

| SLO | Target | Window | Rationale |
|-----|--------|--------|-----------|
| `inference_latency_p95 ≤ 100ms` | 99% of measurement windows | 30-day rolling | From NFR-2.1 |
| `inference_error_rate ≤ 0.1%` | 30-day rolling | — | Robustness for users |
| `inference_calibration_ece ≤ 0.05` | On every evaluation | — | From Model Card §4.1 |
| `ingestion_success_rate ≥ 95%` | 30-day rolling | — | Allow for source outages |
| `ingestion_per_source_duration_p95 ≤ documented target` | 30-day rolling | — | See [INGESTION.md §6](../04-data/INGESTION.md#6-performance-targets) |
| `ingestion_data_quality_pass_rate ≥ 99%` | 30-day rolling | — | Fail loud, not silent |
| `optimizer_solve_latency_p95 ≤ 60s` | 95% of solves | — | From NFR-2 + API_SPEC §6 |
| `optimizer_solution_quality ≥ 0.98` | For greedy fallback | — | Within 2% of ILP optimum |
| `reproduce_success_rate = 100%` | Must always pass at tagged releases | — | Critical for paper |
| `ci_pass_rate ≥ 95%` | 30-day rolling on main | — | Healthy development |
| `test_coverage ≥ 80%` | On critical modules | — | From NFR-4.3 |

### 3.2 Error Budgets

Where applicable, error budgets = 1 - SLO:

| SLO | Budget (30d) | Use |
|-----|--------------|-----|
| `inference_latency_p95 ≤ 100ms` | 1% of time | Absorbs GC pauses, cold starts |
| `inference_error_rate ≤ 0.1%` | 1 per 1000 | Absorbs genuine edge cases |
| `ingestion_success_rate ≥ 95%` | 1.5 days / 30 days | Absorbs upstream outages |
| `ci_pass_rate ≥ 95%` | ~1 PR in 20 | Absorbs flakes |

### 3.3 SLOs NOT Defined (Intentionally)

- **Availability SLO.** v1 is not a service; has no uptime. v2 may add.
- **Throughput SLO.** Single-user tool; demand is bounded.
- **Recovery time SLO.** Not a 24/7 service.

---

## 4. Monitoring Implementation

### 4.1 Data Sources

| SLI | Source | Mechanism |
|-----|--------|-----------|
| Ingestion metrics | Ingestion logs (JSON) | Parse manifests, aggregate |
| Inference metrics | Prometheus-style counters/histograms in code | Local collection |
| Code health | GitHub Actions outputs + Codecov | CI integration |
| Calibration | Validation-set evaluations | Scheduled notebook |

### 4.2 Dashboard (v2 scope)

For v1: manual inspection of metrics files.  
For v2 if adopted operationally: Grafana dashboard with SLI/SLO burn-down.

### 4.3 Alerting

v1 has no paged alerts (single developer; no on-call rotation).

Quality alerts that MUST fire (logged prominently at run end):
- Ingestion validation fails
- Calibration ECE drift > 0.03 between runs
- CI fails on main
- Reproduce pipeline fails

---

## 5. Review Cadence

SLOs reviewed:
- On any major version release
- Quarterly
- Whenever an SLO is repeatedly missed (trigger: 2 consecutive months)

Breaches of critical SLOs (calibration, reproducibility) trigger an incident — see [INCIDENT_RESPONSE.md](./INCIDENT_RESPONSE.md).

---

## 6. Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-04-17 | Initial SLOs |
