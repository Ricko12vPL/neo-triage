# Executive Summary: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Reviewers** | TBD (solicit from NASA CNEOS / MPC / ESA NEOCC / LCO) |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |
| **Version** | 1.0 |

---

## The 30-Second Summary

The Vera C. Rubin Observatory's LSST begins full operations in 2026 and will generate ~130 candidate Near-Earth Objects per night — **8× the current rate**. Only ~8% will be genuine NEOs; the rest are contaminants (mostly undiscovered faint main-belt asteroids). The global network of follow-up telescopes, which confirms and characterizes these candidates, **cannot scale 8×** and has no automated system for intelligently prioritizing which candidates to observe.

Without intervention, most follow-up telescope time will be wasted on contaminants, and genuinely hazardous objects risk going unconfirmed. This is not a theoretical concern — the 2024 YR4 event (Torino 3) required 50+ observatories and 350+ observations over several months; the next such event will arrive amid LSST's data deluge.

**`neo-triage`** is a research-grade Bayesian prioritization system that ingests NEO candidates from all major surveys in near-real-time, enriches them with cross-survey context (what other telescopes saw or didn't see in the same sky region), and produces a ranked follow-up target list optimized against the global telescope budget.

**Deliverable:** Peer-reviewed paper (arXiv → PSJ/A&A) + open-source Python package adopted by the follow-up community.

---

## Why This Matters

**For NASA PDCO:** Directly addresses a 2025 NASA OIG recommendation to prepare ground-based observatories for LSST-era follow-up demand.

**For MPC/CNEOS:** Operational solution to the NEOCP triage problem flagged by Vereš et al. (2025) and Wagg et al. (2024).

**For the follow-up community:** Free tool that improves the ratio of confirmed NEOs per telescope-hour.

**For planetary defense broadly:** Reduces the probability that a hazardous object slips through unconfirmed because observers were busy on a false alarm.

---

## Problem in One Sentence

When LSST floods NEOCP with ~120 fake candidates per night alongside ~10 real ones, follow-up telescopes will waste >90% of their time on contaminants unless a smarter prioritization system replaces today's single-score heuristic (`digest2`).

---

## Solution in One Sentence

A Bayesian hierarchical model that fuses orbital dynamics, cross-survey observational context, and space weather conditions into a probability-of-NEO estimate, then feeds it into an integer-linear-programming optimizer that schedules the global follow-up network for maximum information gain.

---

## What's Novel

Three things, in descending order of importance:

1. **Cross-survey context features** — If ATLAS surveyed a sky region 2 hours ago to V=19.7 and saw nothing, that "negative observation" is *differently* informative for a V=21 NEO candidate vs a V=18 MBA candidate. No existing system (digest2, Scout, NEOfixer, ESA Priority List) uses this signal systematically.

2. **Global optimization, not per-station** — NEOfixer produces station-specific rankings. `neo-triage` solves the allocation problem across all participating telescopes simultaneously, accounting for geographic diversity and capability differences.

3. **Value-of-information framing** — Priorities are driven by expected reduction in orbital uncertainty (or impact probability), not by a heuristic importance score.

---

## Success Criteria (Abbreviated)

| Metric | Target | Rationale |
|--------|--------|-----------|
| Non-NEO rejection rate | > 85% | Must beat Vereš et al. 2025 baseline (80%) |
| Hazardous NEO recall | ≥ 99% | Cannot miss a PHA — hard floor |
| Follow-up efficiency gain (simulation) | > 50% | Headline result for paper |
| Peer-reviewed publication | Accepted at PSJ or A&A | Academic credibility |
| External adopter | ≥ 1 follow-up network evaluating | Real-world validation |

Full criteria: [01-product/PRD.md](../01-product/PRD.md#success-criteria)

---

## Investment Required

**Personnel:** 1 independent researcher, ~18 weeks full-scope effort (amortized across other commitments).

**Infrastructure:**
- Compute: Local workstation for development; cloud (~$100-500/mo) for large-scale simulations
- Storage: ~100 GB (raw + processed data)
- API access: Free (NASA API, MPC data, JPL SBDB all open)

**External dependencies:** None that require contracts. Optional: outreach to MPC / CNEOS / LCO for feedback (no gating dependency).

---

## Risks (Top 3)

1. **Competing paper published during research window.** Mitigation: distinctive cross-survey-context approach; weekly arXiv monitoring; pivot plan ready.
2. **MPC NEOCP historical data access limited.** Mitigation: Vereš et al. 2025 supplementary data is published; fallback is reconstruction from public MPEC archives.
3. **Space weather correlation is null.** Mitigation: null result is still publishable and reduces paper scope but doesn't kill it; primary contribution is cross-survey Bayesian framework, not space weather.

Full risk register: [02-design/TDD.md §11](../02-design/TDD.md#11-risks)

---

## Timeline

```
2026 Q2 │ Data pipeline    ████████████
2026 Q3 │ Model + Optimizer            ████████████
2026 Q4 │ Paper writing                            ████████
2027 Q1 │ OSS release + follow-ups                         ██████
```

Detailed: [10-launch/LAUNCH_PLAN.md](../10-launch/LAUNCH_PLAN.md)

---

## Decision Requested

None. This is an independent research project with no blocking approvals required. Document exists for stakeholder awareness and to invite external review from the planetary defense community.

---

## Next Read

- Engineers → [02-design/TDD.md](../02-design/TDD.md)
- Product/Science stakeholders → [01-product/PRD.md](../01-product/PRD.md)
- Everyone → [99-appendix/GLOSSARY.md](../99-appendix/GLOSSARY.md) (if astronomy acronyms are unfamiliar)
