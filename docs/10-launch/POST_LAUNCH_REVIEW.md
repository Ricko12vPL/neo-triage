# Post-Launch Review Template: neo-triage

| | |
|---|---|
| **Template Version** | 1.0 |
| **Last Updated** | 2026-04-17 |
| **Trigger** | 30 / 90 / 180 days after OSS v1.0 release |

Structure for reviewing outcomes against [LAUNCH_PLAN.md](./LAUNCH_PLAN.md). One review per milestone.

---

## 1. Review Metadata

```
Review Date: _____
Reviewer(s): _____
Milestone: [ ] 30-day   [ ] 90-day   [ ] 180-day
Status: [ ] On track   [ ] Concerns   [ ] Significant deviation
```

---

## 2. Outcomes vs Plan

### 2.1 Success Metrics Scorecard

For each metric from [LAUNCH_PLAN §7](./LAUNCH_PLAN.md#7-success-metrics-launch):

| Metric | Target | Actual | Status | Notes |
|--------|--------|--------|--------|-------|
| External installs | ≥ N | ? | 🟢🟡🔴 | |
| arXiv downloads | — | ? | info only | |
| External users engaged | ≥ N | ? | 🟢🟡🔴 | |
| Follow-up inquiries | ≥ N | ? | 🟢🟡🔴 | |
| Citations | ≥ N | ? | 🟢🟡🔴 | |
| Dataset accesses | ≥ N | ? | 🟢🟡🔴 | |

### 2.2 Scientific Impact

- Citations received: list
- Papers building on this work: list
- Community feedback (positive, negative, constructive): summary
- Invited talks or presentations: list

### 2.3 Adoption Signals

- Stars / forks on GitHub
- pip install count
- Zenodo download count
- GitHub issues filed (bug vs feature)
- GitHub discussions activity

### 2.4 Follow-up Observer Engagement

Primary user community:

- LCO / ESA NEOCC / CSS feedback received?
- Any network considering integration?
- Amateur observer reach?

---

## 3. What Worked Well

Sections to populate:

**Technical:**
- [What aspects of the system performed as hoped]

**Process:**
- [What parts of the plan worked]

**Community:**
- [What parts of dissemination resonated]

---

## 4. What Could Be Improved

**Technical debt identified:**
- [Components needing refactor]
- [Performance issues surfaced]
- [Architecture decisions to revisit]

**Documentation gaps:**
- [Common questions from users indicating missing docs]

**Process issues:**
- [Timeline slips and root causes]
- [Communication gaps]

---

## 5. Unexpected Outcomes

- **Positive surprises:** [things we didn't plan for but happened]
- **Negative surprises:** [things that didn't go as expected]
- **Neutral learnings:** [things we just learned]

---

## 6. Scientific Validity Check

**Post-publication review questions:**

- Have any errors been identified in the paper?
- Has anyone failed to reproduce results? If so, investigated?
- Has the model shown calibration drift with new data?
- Have we learned anything that changes conclusions?

If errors found, trigger [INCIDENT_RESPONSE.md](../08-operations/INCIDENT_RESPONSE.md) procedures.

---

## 7. Decisions & Action Items

### 7.1 Strategic Decisions

Based on this review, decide:

- [ ] Continue active development?
- [ ] Scope v1.1?
- [ ] Initiate v2 design?
- [ ] Hand off to community (if any)?
- [ ] Archive gracefully?

### 7.2 v1.1 Candidate Items

Based on user feedback:

| # | Item | Priority | Effort | Notes |
|---|------|----------|--------|-------|
| 1 | | | | |
| 2 | | | | |

### 7.3 v2 Considerations

Longer-term investments worth considering:

- [ ] NEO Surveyor integration (when launched)
- [ ] Real-time API service
- [ ] Additional user stories from observer feedback
- [ ] Cross-survey partnerships

---

## 8. Lessons Learned

Candid reflection for future projects:

**Would do again:**
- ...

**Would do differently:**
- ...

**Specific advice to a future self:**
- ...

---

## 9. Review Sign-off

```
Reviewer: ______________  Date: ______________
```

---

## 10. Appendix: Raw Data

Attach or link:
- GitHub analytics export
- PyPI download statistics
- Zenodo access metrics
- User feedback summaries
- Citation report (Google Scholar / ADS)
