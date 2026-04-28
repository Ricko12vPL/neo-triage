# ADR-011: Pursue Full Papers Project from 17.04 Docs

**Date:** 2026-04-27
**Status:** ACCEPTED
**Supersedes:** None (extends ADR-001 through ADR-010)
**Related:** All 35 documents in `neo-triage-docs/` from 2026-04-17

---

## Context

The hackathon submission `neo-triage-hack` (April 21-26, 2026) shipped a working system that demonstrates planetary-defense-grade NEO triage using a hybrid Bayesian classifier + Claude Opus 4.7 expert reasoning. The submission won bonus prize potential through novel features:

- DISSENT mechanism (LLM peer to GBM, can override classifier)
- Imminent Impactors Library (6 historically verified pre-impact predictions)
- Real ESA YR4 corridor reproduction
- 24/7 Managed Agent autonomous operation

Independently, on 2026-04-17 (4 days before hackathon kickoff), the author authored a complete enterprise-grade documentation set of 35 markdown files specifying a different system: a `numpyro` hierarchical Bayesian classifier targeted at peer-reviewed publication (arXiv → PSJ/A&A) with no LLM dependency, oriented toward calibrated uncertainty as a hard requirement (ADR-001).

The author has decided (2026-04-27, post-hackathon submission) to pursue the full papers project specified in the 35 docs, treating the hackathon submission as a portfolio piece and proof-of-concept for the broader scientific work.

## Decision

The author commits to executing the full scope of the 35 documents from 2026-04-17 as a separate project under repository `Ricko12vPL/neo-triage` (separate from `neo-triage-hack`), at a budget of 8 hours per week, targeting:

- arXiv preprint submission: December 2026
- OSS package v1.0: January 2027
- Peer review (PSJ or A&A): Q2 2027 acceptance target

The project will follow all architectural decisions ADR-001 through ADR-010 as authored on 2026-04-17, including:

- Hierarchical Bayesian model (not LLM-based)
- Parquet lakehouse storage (not database)
- Python 3.12 + Polars + numpyro stack
- Batch/offline architecture for v1 (not real-time)
- MIT license, open science compliance

## Consequences

### Accepted positive consequences

- **Authentic scientific contribution.** The `numpyro` hierarchical Bayesian model with cross-survey context features represents novel work suitable for peer-reviewed publication. The hackathon submission, while functional, doesn't clear the publication novelty bar (it's a system integration of existing techniques).
- **Rigor.** The 35 docs enforce FAANG-style discipline (ADRs, RFCs, threat models, SLOs) on a research project. This produces durable documentation and reproducibility.
- **Career signal.** A research project with arXiv preprint + open-source package + peer-reviewed publication is a stronger long-term portfolio signal than a hackathon project alone. Particularly relevant for Palantir FDSE and Google L3 trajectories.
- **Domain value.** The follow-up community (LCO, ESA NEOCC, CSS) genuinely lacks systematic prioritization tools; this work fills a real gap (Vereš 2025, Wagg 2024 motivation).

### Accepted negative consequences

- **9-month commitment.** From 2026-04-27 baseline, ~27-34 weeks calendar time at 8h/week to OSS v1.0. Author has competing commitments (Airbus full-time, Master's thesis, Palantir prep, Google prep, X_Quant). Risk: timeline slip.
- **Architectural divergence from hackathon.** ~60-70% of code requires rewriting (different storage, different ML approach, no LLM, no frontend). Cannot incrementally migrate `neo-triage-hack` codebase; new repo with new architecture.
- **No LLM contribution.** The DISSENT mechanism (most creative use of Opus 4.7 in hackathon) does not appear in papers project. Justified per ADR-001 (calibrated uncertainty requirement) and architectural clarity for publication.
- **Risk of competing publication.** R-1 from TDD §11.1 is now active for 9-month window. Mitigation: weekly arXiv monitoring, pivot plan ready.
- **Solo execution.** No co-author. No domain expert pre-engaged. Risk of insufficient scientific peer review in beta phase.

### Decision boundaries

This decision does NOT include:

- **Modification of hackathon submission.** `neo-triage-hack` repo and Cerebral Valley submission stand as final. No retrospective changes.
- **Frontend in papers project v1.** PRD §1.5 explicit out-of-scope.
- **Real-time integration in papers project v1.** ADR-006 explicit batch/offline.
- **LLM expert reasoning in primary contribution.** Future work mention in paper §6 only.

## Alternatives considered

### Alternative 1: Continue iterating hackathon repo

Take the `neo-triage-hack` codebase and incrementally add components from the 35 docs to it.

**Rejected because:**
- Storage architecture incompatible (PostgreSQL vs Parquet lakehouse)
- LLM dependency in hackathon contradicts ADR-001 of papers project
- Frontend creates ongoing maintenance overhead with zero scientific value
- Mixed architecture would require explanation in paper that complicates contribution narrative

### Alternative 2: Pursue companion paper of hackathon

Write a paper specifically about the hackathon's DISSENT mechanism + LLM-augmented classifier, separate from the 35-doc papers project.

**Rejected because:**
- Author has limited research time; pursuing two papers in parallel halves both
- LLM-augmented planetary defense is more speculative; harder to validate
- The 35-doc papers project has clearer success criteria and pre-existing literature foundation (Vereš 2025, Wagg 2024)
- Decision can be revisited in 2027 after primary paper accepted

### Alternative 3: Drop both, focus on Master's thesis + career prep

Treat hackathon as portfolio piece, abandon papers project, focus 100% on Master's thesis (Collegium Civitas) + Palantir FDSE / Google L3 interview preparation.

**Rejected because:**
- 8h/week is sustainable alongside other commitments per author's assessment
- Papers project produces a publication credential that strengthens Palantir/Google candidacy
- Domain expertise differentiator (Airbus aerospace + planetary defense) is rare and worth doubling down on
- Walking away from 35 docs of completed planning would be wasteful

## Implementation

### Repository

- **Public GitHub:** `Ricko12vPL/neo-triage` (separate from `neo-triage-hack`)
- **License:** MIT (code), CC-BY-4.0 (data/documentation)
- **Branch model:** `main` for releases, feature branches for work in progress
- **Versioning:** SemVer 2.0 per ADR-009

### Cadence

- **Weekly:** 8 hours focused work (suggested: 1h evenings Mon-Fri + 3-4h Saturday)
- **Sunday off rule:** No neo-triage work; reserved for life/X_Quant/thesis
- **Sunday evening reality check:** 15 min review of week's progress

### Decision gates

- **Gate 0 (Week 1, May 3):** Reality check passes (Vereš data, numpyro, NEOMOD3, MPC archive)
- **Gate 1 (June 28):** Phase 1 complete (data foundation)
- **Gate 2 (August 30):** Phase 2 complete (model + optimizer)
- **Gate 3 (October 31):** Paper draft 80% complete
- **Gate 4 (December 31):** arXiv submission

If any gate fails: scope-cut per `04_REALITY_CHECK_PROTOCOL.md` rather than abandoning entirely.

### Documentation discipline

- All commits reference TDD/PRD/Model Card section numbers
- All ADRs added to `02-design/DESIGN_DECISIONS.md`
- All deviations from 35-doc plan documented as new ADRs
- Project journal in `06_PROJECT_JOURNAL.md` updated weekly

### Connection to hackathon submission

- `neo-triage-hack` README links to `neo-triage` as "v2 follow-up research"
- `neo-triage` README acknowledges hackathon as proof-of-concept
- Imminent Impactors Library catalog reused as supplementary dataset (Zenodo release)
- Hackathon experience documented in paper §1.4 motivation if appropriate

## Reviewers

This ADR is signed off by:

- **Author:** Kacper Saks (2026-04-27)
- **External reviewers:** None (solo decision; project has no formal team)

This ADR will be revisited if any of:

- Gate 0 fails (early reality check)
- 2 consecutive weekly reality checks show RED
- Competing arXiv paper publishes substantively similar contribution
- Author's life circumstances change materially (job change, health, family)

## References

- `01_GAP_ANALYSIS.md` — Per-component decision matrix
- `02_PHASE1_ROADMAP.md` — Detailed Week 1-9 breakdown
- `04_REALITY_CHECK_PROTOCOL.md` — Scope-cut decision rules
- `neo-triage-docs/02-design/TDD.md` — Canonical design (35-doc project)
- `neo-triage-docs/01-product/PRD.md` — Product requirements (35-doc project)
- `neo-triage-docs/02-design/DESIGN_DECISIONS.md` — ADRs 001-010

---

## Change log

| Version | Date | Changes |
|---|---|---|
| 1.0 | 2026-04-27 | Initial ADR — decision to pursue full papers project |
