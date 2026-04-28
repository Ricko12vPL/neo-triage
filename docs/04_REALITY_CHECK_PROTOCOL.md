# Reality Check Protocol

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | ACTIVE |
| **Last Updated** | 2026-04-27 |
| **Purpose** | Prevent scope creep, prevent burnout, identify when scope-cut is needed |

---

## Why this document exists

The 35-doc papers project is a **9-month commitment at 8h/week**. Without disciplined review, two failure modes emerge:

1. **Silent scope creep** — adding "small" features that aggregate to weeks of slip
2. **Silent burnout** — pushing through warning signs until project dies

This protocol creates explicit checkpoints at multiple cadences.

---

## Weekly reality check (every Sunday evening, 15 min)

### Step 1: Time accounting

Honestly log hours actually worked on neo-triage this week.

| Hours | Status | Action |
|---|---|---|
| 0-4h | RED | Skipped or under-invested. Investigate why. |
| 4-7h | YELLOW | Below budget. Identify blocker. |
| 7-9h | GREEN | On track |
| 9-12h | YELLOW (overheating) | Slow down. Check Sunday-off rule. |
| 12+h | RED (burnout risk) | Stop. Take rest week if needed. |

### Step 2: Progress vs week's exit criteria

Open `02_PHASE1_ROADMAP.md` (or current phase). Check this week's exit criteria.

| Status | Criterion |
|---|---|
| ✅ | All exit criteria met |
| 🟡 | Most met, one slipping by ≤1 week |
| 🔴 | Multiple criteria slipping or one slipping by >1 week |

### Step 3: Risk landscape

Quick check on TDD §11 risk register:

- **R-1 (competing paper):** scan arXiv astro-ph.EP for recent uploads
- **R-2 (NEOCP data):** any access issues this week?
- **R-12 (burnout):** how do I feel? Sustainable pace?

### Step 4: Trigger decisions

| Combination | Action |
|---|---|
| GREEN hours + ✅ progress | Continue as planned |
| YELLOW hours + ✅ progress | Investigate but no action needed |
| GREEN hours + 🟡 progress | Reassess scope, perhaps reschedule |
| YELLOW hours + 🟡 progress | Sit with it 1 more week before action |
| Any + 🔴 progress | Invoke scope-cut review (see below) |
| RED hours (any kind) | Stop new work, address root cause |

### Step 5: Update journal

Open `06_PROJECT_JOURNAL.md`. Add entry:

```
## Week N (YYYY-MM-DD)
- Hours: X.Xh
- Progress: [GREEN/YELLOW/RED]
- Wins: [3 bullets]
- Blockers: [1-2 bullets]
- Next week focus: [1 sentence]
```

---

## Monthly reality check (last Sunday of month, 1h)

### Step 1: Phase milestone review

Compare actual progress to phase milestone target. Examples:

- Phase 1 milestone (June 28): All 11 connectors functional. By June 1: should be ~70% there. By May 4: ~30%.

### Step 2: Burn rate analysis

| Hours actually spent | Hours planned | Status |
|---|---|---|
| 100% of plan | 32h | On track |
| 80% of plan | <26h | Trending below; sustainable but slower |
| 120%+ of plan | >38h | Trending above; check Sunday-off, consider scope-cut |

### Step 3: External landscape

- arXiv search: "NEOCP" OR "near-Earth" + "Bayesian" OR "machine learning" — any new papers?
- Vereš et al. follow-up papers? (R-1 trigger)
- Rubin/LSST status updates? (Affects timeline assumptions)

### Step 4: Personal sustainability check

Honest answer to:
- Am I tired in a way that's not getting better?
- Is my Master's thesis suffering?
- Is X_Quant suffering?
- Are interview prep / Airbus job suffering?
- Am I happy when I work on neo-triage?

If 3+ "yes" to negative, consider scope-cut or pause.

### Step 5: Roadmap adjustment

Update Phase roadmap document if needed. Document any deviations as ADR if architectural.

---

## Phase-end retrospective (end of each phase)

### Step 1: Quantitative review

- Hours spent vs planned (Phase 1: 72h planned)
- Calendar weeks elapsed vs planned (Phase 1: 9 weeks)
- Lines of code, tests, docs produced
- Test coverage achieved
- Critical issues encountered

### Step 2: What worked

3-5 things that worked well. Examples: connector ABC pattern, Sunday-off rule, weekly cadence.

### Step 3: What didn't

3-5 things that didn't work. Examples: estimate accuracy on specific component, communication with domain expert, MPC pointings parsing.

### Step 4: Adjust next phase

Apply learnings to next phase plan. Update relevant docs.

---

## Scope-cut decision rules

Triggered when 🔴 progress for 2 consecutive weeks, or month-end shows >30% under plan.

### Cut levels (in order of preference)

#### Cut Level 1: Drop space weather (R-12 mitigation, TDD §11.1)

- **What you cut:** All NASA DONKI + NOAA SWPC ingestion. Drop F-E feature family from MODEL_CARD.
- **Effort saved:** ~12-16h (Phase 1 Week 5 mostly)
- **Cost:** Paper has narrower scope. Cannot publish "space weather effect on NEO discovery" findings. Primary contribution (cross-survey context Bayesian classifier) unaffected.
- **Implementation:** Remove F-E from feature engineering, add note in paper §6 future work.

#### Cut Level 2: Simpler Bayesian model

- **What you cut:** Reduce hierarchical model from 4 levels to 2 levels (Population prior + Tracklet likelihood only).
- **Effort saved:** ~15-20h (Phase 2)
- **Cost:** Less novel contribution. Cross-survey context becomes feature in flat model rather than dedicated likelihood level. Paper still publishable.

#### Cut Level 3: Single-network optimizer instead of global

- **What you cut:** ILP optimizer simplified to per-network ranking only (drop global allocation).
- **Effort saved:** ~10-12h (Phase 2)
- **Cost:** Loses one of three novel contributions. NEOfixer-equivalent rather than improvement.

#### Cut Level 4: Replay-only validation, no LSST simulation

- **What you cut:** Drop simulation harness for LSST scenarios. Validate only via historical replay.
- **Effort saved:** ~16-20h (Phase 3)
- **Cost:** Cannot quantify LSST-era efficiency gains. Paper headline weakens significantly.

#### Cut Level 5: Submit infrastructure paper instead

- **What you cut:** Drop classifier as primary contribution. Submit dataset + pipeline + tools paper.
- **Effort saved:** ~30-40h (most of Phase 2-3)
- **Cost:** Different (lower-impact) paper. But still a publication and useful contribution.

#### Last resort: Pause project, ship what's done

- **What you cut:** Everything not yet shipped.
- **Effort saved:** Variable
- **Cost:** No publication.
- **What you keep:** Whatever code/data/docs are complete, released as v0.x with "abandoned, public for reference" note.

---

## Hard stop criteria

These trigger **automatic project pause** for restoration:

1. **Health red flag.** Sleep <6h consistently for 2+ weeks. Doctor visit recommended.
2. **Job risk.** Airbus performance review feedback indicates issue.
3. **Master's thesis defense at risk.** Thesis adviser flags concern.
4. **Family/relationship strain.** Specific conversation indicating concern.
5. **Competing publication.** Substantively identical paper appears on arXiv.

In any of these cases:
- Stop work immediately
- Address root cause first
- Reassess project priority before resuming

---

## Sunday-off rule (sacred)

**Sunday is reserved for:**
- Family / friends / partner
- Master's thesis (if needed)
- X_Quant (if scheduled)
- Reading, walking, anything restorative

**Sunday is NOT for:**
- Coding neo-triage
- Reading neo-triage docs
- Even thinking about neo-triage logistics

**Exception:** 15-min Sunday evening reality check is NOT considered "work" — it's the meta-protection of the work.

If Sunday-off rule is broken 2 weeks running, it's a YELLOW signal. 3 weeks running, RED.

---

## Burnout early warning signs

Watch for these:

- Skipping the Sunday-off rule frequently
- Procrastinating starting work sessions
- Tasks that estimated 2h consistently taking 4h+
- Loss of curiosity about astronomical results
- Avoiding the journal, the docs, the code
- Dreading rather than anticipating sessions

**If 2+ signs present for 2+ weeks:** mandatory 1-week break. Then reassess.

---

## Emergency contacts (project-level)

When unsure whether to push through or stop:

- **Solo project, no escalation path.** This is both freedom and risk.
- **Self-reflection prompt:** "If a friend was working on this and showed me my own warning signs, what would I tell them?"
- **External grounding:** Master's thesis adviser, partner, or trusted friend can serve as reality check.

---

## Change log

| Version | Date | Changes |
|---|---|---|
| 1.0 | 2026-04-27 | Initial reality check protocol |
