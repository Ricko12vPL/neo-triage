# User Research: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT — to be updated with real interviews |
| **Last Updated** | 2026-04-17 |

Documented understanding of target users, pain points, and needs. For v1, this is based on literature review and secondary sources; primary interviews planned for β phase.

---

## 1. User Segments

### 1.1 Primary Users

**P-1: Professional follow-up observers**

| | |
|---|---|
| Who | Astronomers at LCO, ESA NEOCC, CSS, LOT, other networks |
| Size | ~10 networks globally |
| Goals | Maximize NEO confirmations per telescope-hour |
| Workflows | Receive alerts / check NEOCP → prioritize manually or via NEOfixer / observe → submit astrometry |
| Current tools | digest2 scores, Scout ratings, NEOfixer, NEOExchange, internal scripts |

**P-2: Amateur follow-up observers**

| | |
|---|---|
| Who | Advanced amateurs with MPC-registered codes |
| Size | ~200 active sites |
| Goals | Contribute meaningfully without duplicating pros |
| Constraints | Smaller apertures (0.2–0.6m), fewer nights |
| Current tools | NEOCP page, manual judgment, community forums |

### 1.2 Secondary Users

**S-1: NASA PDCO analysts**

| | |
|---|---|
| Who | Program analysts at NASA Planetary Defense Coordination Office |
| Goals | Understand and improve follow-up ecosystem efficiency |
| Decision role | Policy, funding, coordination |

**S-2: Planetary defense researchers**

| | |
|---|---|
| Who | Academic researchers studying NEO discovery, population, follow-up |
| Size | ~200 globally |
| Goals | Use quality datasets + methods for own research |

**S-3: Peer reviewers**

| | |
|---|---|
| Who | Journal reviewers evaluating our paper |
| Goals | Verify methods and results independently |

---

## 2. Known Pain Points (from literature + secondary sources)

Sources: Vereš et al. (2025), Wagg et al. (2024), NEOfixer operator discussions, MPC Annual Reports.

### 2.1 For Professional Observers

- **PP-1:** `digest2` is a single score; doesn't differentiate "interesting" from "boring" candidates at similar scores.
- **PP-2:** Follow-up networks work in isolation; risk of duplicated effort or gaps.
- **PP-3:** Allocation decisions are manual; no tool considers the full network's time budget.
- **PP-4:** Scout is reactive to full orbits; limited value at very short arcs (our regime).
- **PP-5:** NEOfixer is CSS-centric; doesn't serve all networks equally.

### 2.2 For Amateur Observers

- **PP-6:** Hard to identify candidates where amateur contribution would meaningfully help.
- **PP-7:** Risk of observing targets already saturated by pros.
- **PP-8:** No clear signal on what a 0.4m telescope can actually detect tonight.

### 2.3 For PDCO / Researchers

- **PP-9:** No reproducible public dataset of historical NEOCP with dispositions + coverage.
- **PP-10:** Hard to evaluate "what-if" scenarios for LSST impact.
- **PP-11:** Follow-up efficiency is not systematically measured.

---

## 3. Hypothesized User Needs

From pain points above, hypothesized needs (to be validated with interviews):

| Need | Evidence Source | Confidence |
|------|-----------------|-----------|
| Ranked target lists with uncertainty | Literature analysis of NEOfixer + discussion | High |
| Cross-network visibility of "who's observing what" | PP-2, PP-3 | Medium |
| Observability-aware ranking (per telescope) | Standard tool feature | High |
| Clear rationale strings ("why this target?") | Common UI feedback in related tools | Medium |
| Historical replay for evaluation | PP-10 | High |
| Open dataset for research | PP-9 | High |

---

## 4. Planned User Research Activities

### 4.1 Phase 1: Literature + Tool Review (α, complete)

- [x] Review Vereš et al. 2025 on NEOCP filtering
- [x] Review Wagg et al. 2024 on LSST impact
- [x] Study NEOfixer operator notes
- [x] Review Scout documentation
- [x] Examine NEOExchange workflow

### 4.2 Phase 2: Observer Interviews (β)

Planned semi-structured interviews (target ≥ 5 observers):

**Questions:**

1. Walk me through tonight's target selection process
2. What tools do you use today?
3. When is target selection hardest?
4. What would a dream tool output look like?
5. Do you collaborate with other networks on targets? How?
6. What would make you adopt a new tool?

**Target sample:**
- 2 professional (LCO, ESA or similar)
- 2 amateur (differing apertures)
- 1 MPC or CNEOS staff

**Deliverable:** Update this doc + relevant adjustments to TDD / PRD.

### 4.3 Phase 3: Usability Feedback on Prototype (β-late)

- Give early adopters access to CLI
- Observe their workflow with logs/screenshare
- Capture confusion points and feature requests

---

## 5. Persona Sketches

Informal personas to guide design. To be refined with real interview data.

### 5.1 Persona A: "Maria" — LCO Queue Observer

- PhD astronomer, 8 years at LCO
- Monitors queue at dusk, makes adjustments based on weather/priorities
- Uses NEOfixer, their own scripts, Twitter for community signals
- Values: efficiency, low-friction decision support
- Needs: dependable, fast ranking; good rationale strings; not yet another thing to check

### 5.2 Persona B: "Tomas" — Amateur in Spain

- Retired engineer, 0.4m SCT in his backyard
- Observes ~100 nights/year
- Contributes confirmations regularly; has been cited in MPECs
- Values: meaningful contribution, community
- Needs: "is this worth my night?"; not drowning in noise

### 5.3 Persona C: "Dr. Chen" — CNEOS Researcher

- Studies NEO discovery statistics
- Uses ADS, public data, writes own pipelines
- Values: reproducibility, scientific rigor, citable assets
- Needs: clean dataset + paper he can cite; not a product pitch

---

## 6. Use Cases → User Journeys

Full journeys: [PRD §3 — User Stories](./PRD.md#3-user-stories). Summary mapping:

| User | PRD User Story |
|------|----------------|
| P-1 (Maria) | US-1: Follow-up observer on a clear night |
| S-1 | US-2: NASA PDCO analyst |
| P-2 (Tomas) | US-3: Amateur observer |
| S-3 | US-4: Peer reviewer |
| S-2 (Dr. Chen) | US-5: Planetary defense researcher |

---

## 7. Competitive / Adjacent Tools

| Tool | Vendor | Strength | Gap (our opportunity) |
|------|--------|----------|---------------------|
| NEOfixer | CSS | Per-station benefit/cost; production-ready | Heuristic only; CSS-focused |
| Scout | JPL | Real-time hazard | Not a prioritizer |
| NEOExchange | LCO | Target management | LCO-specific |
| Priority List | ESA NEOCC | Operational priorities | Limited scope |
| digest2 | MPC | Universal signal | Single score; no context |

Our position: complementary to all of these. We use their outputs as features.

---

## 8. Known Unknowns

Questions we can't answer without interviews:

- How much daily/weekly effort do observers spend on target selection?
- What's the latency tolerance (minutes? hours? day-ahead?)
- Do professionals actually want cross-network awareness, or prefer autonomy?
- Will a Python package be usable by observers, or do we need a web UI in v2?
- Is our definition of "follow-up efficiency" aligned with user intuitions?

These get marked as **OPEN** in the PRD and will be closed during β interviews.

---

## 9. Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-04-17 | Initial; literature-based. To be updated with interview data in β. |
