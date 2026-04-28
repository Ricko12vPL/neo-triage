# neo-triage

> **Bayesian prioritization framework for Near-Earth Object follow-up observations in the Rubin/LSST era.**

[![Status: Pre-Alpha](https://img.shields.io/badge/status-pre--alpha-orange)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)]()
[![Python: 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)]()

---

## TL;DR

The Vera C. Rubin Observatory's LSST will generate ~130 NEO candidates per night, of which only ~8% are genuine NEOs. `neo-triage` is a research-grade system that uses cross-survey Bayesian inference to rank these candidates so that follow-up telescopes can efficiently focus on the ~10 real objects instead of wasting time on the ~120 contaminants.

**Primary output:** arXiv paper (astro-ph.EP + astro-ph.IM) + open-source Python package for the planetary defense follow-up community.

---

## Who Should Read What

| Your Role | Start Here |
|-----------|-----------|
| **Exec / non-technical stakeholder** | [01-product/PRD.md](./01-product/PRD.md) — one-pager at the top |
| **Software engineer joining the project** | [02-design/TDD.md](./02-design/TDD.md) — the canonical design doc |
| **ML engineer / data scientist** | [05-ml/MODEL_CARD.md](./05-ml/MODEL_CARD.md) + [05-ml/TRAINING.md](./05-ml/TRAINING.md) |
| **Data engineer** | [04-data/DATA_MODEL.md](./04-data/DATA_MODEL.md) + [04-data/INGESTION.md](./04-data/INGESTION.md) |
| **SRE / on-call** | [08-operations/RUNBOOK.md](./08-operations/RUNBOOK.md) + [08-operations/SLO.md](./08-operations/SLO.md) |
| **Security reviewer** | [07-security/THREAT_MODEL.md](./07-security/THREAT_MODEL.md) + [07-security/PRIVACY.md](./07-security/PRIVACY.md) |
| **External contributor** | [CONTRIBUTING.md](./CONTRIBUTING.md) + [11-governance/RFC_TEMPLATE.md](./11-governance/RFC_TEMPLATE.md) |
| **Astronomy domain expert** | [99-appendix/GLOSSARY.md](./99-appendix/GLOSSARY.md) + [02-design/TDD.md §2](./02-design/TDD.md) |

---

## Document Map

```
neo-triage-docs/
├── README.md                          ← you are here
├── CONTRIBUTING.md                    ← how to contribute
│
├── 00-overview/
│   └── EXECUTIVE_SUMMARY.md           ← 2-page summary for leadership
│
├── 01-product/
│   ├── PRD.md                         ← Product Requirements Document
│   └── USER_RESEARCH.md               ← Follow-up observer interviews & needs
│
├── 02-design/
│   ├── TDD.md                         ← Technical Design Document (CANONICAL)
│   └── DESIGN_DECISIONS.md            ← Key architectural choices + rationale
│
├── 03-architecture/
│   ├── SYSTEM_ARCHITECTURE.md         ← High-level architecture
│   ├── COMPONENTS.md                  ← Per-component deep dives
│   └── DIAGRAMS/                      ← C4 diagrams, flow charts
│
├── 04-data/
│   ├── DATA_MODEL.md                  ← Schema definitions
│   ├── INGESTION.md                   ← Source systems + pipelines
│   ├── DATA_QUALITY.md                ← Validation, SLAs on data
│   └── LINEAGE.md                     ← Data provenance
│
├── 05-ml/
│   ├── MODEL_CARD.md                  ← Bayesian classifier spec
│   ├── TRAINING.md                    ← Training pipeline
│   ├── EVALUATION.md                  ← Metrics, benchmarks
│   └── RESPONSIBLE_AI.md              ← Fairness, uncertainty, limitations
│
├── 06-api/
│   ├── API_SPEC.md                    ← OpenAPI specification
│   └── CLIENT_GUIDE.md                ← How to integrate
│
├── 07-security/
│   ├── THREAT_MODEL.md                ← STRIDE analysis
│   ├── PRIVACY.md                     ← DPIA / data handling
│   └── SECURITY_CONTROLS.md           ← Controls matrix
│
├── 08-operations/
│   ├── RUNBOOK.md                     ← Operational procedures
│   ├── SLO.md                         ← SLI/SLO/SLA
│   ├── MONITORING.md                  ← Metrics, logs, traces
│   └── INCIDENT_RESPONSE.md           ← IR procedures
│
├── 09-testing/
│   └── TEST_STRATEGY.md               ← Test pyramid, coverage targets
│
├── 10-launch/
│   ├── LAUNCH_PLAN.md                 ← Go-to-publication plan
│   └── POST_LAUNCH_REVIEW.md          ← Retrospective template
│
├── 11-governance/
│   ├── RFC_TEMPLATE.md                ← RFC process
│   ├── CODE_REVIEW.md                 ← Review standards
│   └── RELEASE_PROCESS.md             ← Versioning, releases
│
└── 99-appendix/
    ├── GLOSSARY.md                    ← Domain terminology
    ├── REFERENCES.md                  ← Citations
    └── CHANGELOG.md                   ← Documentation changelog
```

---

## Project Status

| Phase | Status | Target |
|-------|--------|--------|
| Documentation | ✅ Complete | Apr 2026 |
| Data ingestion pipeline | 🟡 In progress | May 2026 |
| Bayesian classifier v1 | ⬜ Planned | Jul 2026 |
| Optimization framework | ⬜ Planned | Aug 2026 |
| Simulation harness | ⬜ Planned | Sep 2026 |
| Paper draft | ⬜ Planned | Oct 2026 |
| arXiv submission | ⬜ Planned | Dec 2026 |
| OSS package v1.0 | ⬜ Planned | Jan 2027 |

---

## Quick Links

- **Canonical Design Doc:** [02-design/TDD.md](./02-design/TDD.md)
- **Get Started (Engineer):** [CONTRIBUTING.md](./CONTRIBUTING.md)
- **Runbook (On-Call):** [08-operations/RUNBOOK.md](./08-operations/RUNBOOK.md)
- **Glossary:** [99-appendix/GLOSSARY.md](./99-appendix/GLOSSARY.md)

---

## Document Conventions

- **RFC-style headers** — numbered sections, explicit non-goals, alternatives considered
- **"MUST", "SHOULD", "MAY"** used per [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119)
- **Mermaid diagrams** for architecture (renderable on GitHub)
- **All specs have:** Author, Reviewers, Status, Last Updated
- **Status values:** `DRAFT`, `IN REVIEW`, `APPROVED`, `IMPLEMENTED`, `DEPRECATED`

---

**Author:** Kacper Saks  
**Last Updated:** 2026-04-17  
**Version:** 1.0
