# neo-triage

> **Bayesian prioritization framework for Near-Earth Object follow-up observations in the Rubin/LSST era.**

[![Status: Pre-Alpha](https://img.shields.io/badge/status-pre--alpha-orange)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python: 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)]()
[![CI](https://github.com/Ricko12vPL/neo-triage/actions/workflows/ci.yml/badge.svg)](https://github.com/Ricko12vPL/neo-triage/actions/workflows/ci.yml)

---

## TL;DR

The Vera C. Rubin Observatory's LSST will generate ~130 NEO candidates per night, of which only ~8% are genuine NEOs. `neo-triage` is a research-grade system that uses cross-survey Bayesian inference to rank these candidates so that follow-up telescopes can efficiently focus on the ~10 real objects instead of wasting time on the ~120 contaminants.

**Primary output:** arXiv paper (astro-ph.EP + astro-ph.IM) + open-source Python package for the planetary defense follow-up community.

**This is research software, pre-alpha.** Production use is explicitly out of scope for v1. See [docs/01-product/PRD.md](docs/01-product/PRD.md) §1.4 for non-goals.

---

## Status

| Phase | Status | Target |
|-------|--------|--------|
| Documentation | ✅ Complete | Apr 2026 |
| Data ingestion pipeline | 🟡 In progress | June 2026 |
| Bayesian classifier v1 | ⬜ Planned | Aug 2026 |
| Optimization framework | ⬜ Planned | Aug 2026 |
| Simulation harness | ⬜ Planned | Sep 2026 |
| Paper draft | ⬜ Planned | Oct 2026 |
| arXiv submission | ⬜ Planned | Dec 2026 |
| OSS package v1.0 | ⬜ Planned | Jan 2027 |

---

## Relationship to neo-triage-hack

This repository is the **research-grade follow-up** to a hackathon submission ([neo-triage-hack](https://github.com/Ricko12vPL/neo-triage-hack)) built during Anthropic × Cerebral Valley's "Built with Opus 4.7" hackathon (April 2026). The hackathon project demonstrated a hybrid Bayesian + LLM approach for NEO triage with a working live demo.

This repository pursues a different architecture (pure hierarchical Bayesian, no LLM dependency, batch/offline) per the original 35-document specification authored 2026-04-17. The hackathon project remains available as a portfolio piece and proof-of-concept.

For the architectural divergence rationale, see [ADR-011](docs/02-design/DESIGN_DECISIONS.md#adr-011-pursue-full-papers-project-from-1704-docs).

---

## Quick links

- [Canonical Design Document (TDD)](docs/02-design/TDD.md)
- [Product Requirements Document (PRD)](docs/01-product/PRD.md)
- [Model Card](docs/05-ml/MODEL_CARD.md)
- [Contributing Guide](CONTRIBUTING.md)
- [Glossary](docs/99-appendix/GLOSSARY.md)

---

## What this is NOT

To prevent confusion (PRD §1.4 / ADR-001 / ADR-006):

- ❌ A 24/7 production service
- ❌ A replacement for `digest2`, Scout, or Sentry — it augments
- ❌ An orbit determination system — it consumes JPL orbits
- ❌ A telescope scheduler — it produces ranked target lists, observers decide
- ❌ Real-time (v1 is batch/offline; real-time is v2)
- ❌ LLM-based — calibrated uncertainty requires probabilistic methods, not neural language models

---

## Quickstart (when Phase 1 ships)

```bash
git clone https://github.com/Ricko12vPL/neo-triage
cd neo-triage
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest tests/
```

## Tech stack

| Layer | Choice | Rationale |
|-------|--------|-----------|
| Language | Python 3.12+ | Astronomical ecosystem; author expertise |
| DataFrames | Polars (primary), pandas (compat) | Handles 300M+ observations natively |
| Storage | Apache Parquet (local FS) | Columnar, fast analytical queries |
| Sky grid | HEALPix (`healpy`) | IAU standard sphere pixelization |
| Coordinates | `astropy` | IAU-standard transforms |
| Bayesian modeling | `numpyro` (JAX backend) | GPU-accelerated NUTS |
| Optimization | `PuLP + CBC` (exact); custom greedy (approximate) | Open-source toolchain |
| Testing | `pytest`, `hypothesis` | Property + example-based |
| Linting | `ruff`, `mypy` | Fast, modern, type-safe |
| CLI | `typer` | Auto-generates help |
| Docs | MkDocs + `mkdocstrings` | Renders from docstrings |

Full rationale: [docs/02-design/TDD.md §6](docs/02-design/TDD.md#6-technology-choices).

---

## Repository layout

```
neo-triage/
├── docs/                          ← 35 design documents (source of truth)
├── src/neo_triage/                ← Python package
│   ├── ingestion/                 ← Connectors for 11 data sources
│   ├── data/                      ← Storage layer
│   ├── features/                  ← Feature engineering
│   ├── classifier/                ← numpyro Bayesian model
│   ├── optimizer/                 ← ILP follow-up optimizer
│   ├── simulator/                 ← LSST-era simulation harness
│   ├── plotting/                  ← Paper figure generators
│   ├── io/                        ← File I/O helpers
│   └── cli/                       ← typer CLI
├── tests/                         ← pytest test suite
├── notebooks/                     ← Jupyter notebooks (paper figures)
├── paper/                         ← LaTeX manuscript (Phase 3+)
├── scripts/                       ← Operational scripts
└── .github/workflows/             ← CI/CD
```

---

## Documentation

The full 35-document specification lives in [docs/](docs/). Start with:

| Your role | Start here |
|-----------|-----------|
| Software engineer | [docs/02-design/TDD.md](docs/02-design/TDD.md) |
| ML / data scientist | [docs/05-ml/MODEL_CARD.md](docs/05-ml/MODEL_CARD.md) + [docs/05-ml/TRAINING.md](docs/05-ml/TRAINING.md) |
| Data engineer | [docs/04-data/DATA_MODEL.md](docs/04-data/DATA_MODEL.md) |
| Astronomy domain expert | [docs/99-appendix/GLOSSARY.md](docs/99-appendix/GLOSSARY.md) |
| External contributor | [CONTRIBUTING.md](CONTRIBUTING.md) |

Documents follow RFC-style conventions (numbered sections, explicit non-goals, alternatives considered, RFC 2119 keywords).

---

## License

- **Code:** [MIT](LICENSE)
- **Documentation and data:** CC-BY-4.0 (per ADR-007)

---

## Citation (post-publication)

```bibtex
@article{saks2026_neotriage,
  title = {Optimizing NEO Follow-up Resource Allocation in the LSST Era:
           A Multi-Survey Bayesian Prioritization Framework},
  author = {Saks, Kacper},
  journal = {TBD},
  year = {2026},
  note = {Code: \url{https://github.com/Ricko12vPL/neo-triage}}
}
```

---

## Contact

**Author:** Kacper Saks
**GitHub:** [@Ricko12vPL](https://github.com/Ricko12vPL)
**Domain:** Process Engineer at Airbus Defence and Space, K&S Venture Group co-founder

---

**Last Updated:** 2026-04-27
**Version:** 0.0.1-pre-alpha
