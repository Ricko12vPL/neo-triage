# Launch Plan: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |

Go-to-publication plan for `neo-triage`. Adapted from FAANG launch plans — "launch" here means arXiv preprint → peer review → OSS release rather than a traditional product launch.

---

## 1. Launch Definition

What we are launching:

1. **The paper** (primary) — arXiv preprint, then PSJ/A&A
2. **The OSS package** — pip-installable, versioned, documented
3. **The dataset release** — Zenodo DOI, cross-matched NEOCP + coverage
4. **The documentation site** — GitHub Pages

A launch is **not**:
- A production service
- A hosted API (v2 scope)
- A commercial offering

---

## 2. Phases & Gates

```mermaid
flowchart LR
    A[α Development] --> G1{Gate 1:<br/>Internal MVP}
    G1 --> B[β Review]
    B --> G2{Gate 2:<br/>Reviewer sign-off}
    G2 --> C[Preprint]
    C --> G3{Gate 3:<br/>arXiv feedback}
    G3 --> D[Journal Submission]
    D --> G4{Gate 4:<br/>Acceptance}
    G4 --> E[OSS v1.0]
    E --> F[Post-launch]
```

### 2.1 α — Development (current)

**Audience:** Author only.

**Completion criteria:**
- All components functional
- MVP success criteria met (see [PRD §4.1](../01-product/PRD.md#41-minimum-viable-paper-mvp))
- Full test suite passing
- Paper draft at 80%+

**Target date:** Week 13 of plan (Aug 2026)

**Gate 1:** Self-assessment via a formal checklist. If not passed: do not proceed.

### 2.2 β — Review

**Audience:** 2-3 close collaborators or domain experts (solicited feedback).

**Activities:**
- Share full draft + repo link under NDA-like understanding
- Collect written feedback (2 weeks)
- Incorporate major feedback
- Re-evaluate success criteria

**Completion criteria:**
- Domain expert signs off on scientific content
- ML reviewer signs off on methods
- No blocker concerns open

**Target date:** Week 16 (Sep-Oct 2026)

**Gate 2:** Explicit written sign-off from at least 2 reviewers.

### 2.3 Preprint — arXiv

**Audience:** Public (arXiv).

**Activities:**
- Submit to astro-ph.EP (primary) + astro-ph.IM (cross-listed)
- Attach code repo + dataset DOI in paper
- Announce on social channels
- Monitor feedback for 2-4 weeks before journal submission

**Completion criteria:**
- Preprint live on arXiv
- No immediate retraction-worthy feedback

**Target date:** Week 17 (Oct 2026)

**Gate 3:** Community feedback review; proceed to journal if no major concerns.

### 2.4 Journal Submission

**Target venues (in order of preference):**
1. **Planetary Science Journal (PSJ)** — open-access, planetary-focused
2. **Astronomy & Astrophysics (A&A)** — broad astronomy, rigorous
3. **The Astronomical Journal (AJ)** — fallback

**Activities:**
- Submit
- Respond to reviewers (typically 1-2 rounds, 3-6 months)

**Completion criteria:**
- Accepted for publication

**Target date:** Acceptance by Q2 2027 (typical review timeline)

**Gate 4:** Journal acceptance letter.

### 2.5 OSS v1.0

**Audience:** Planetary defense community, broader astronomy / data science.

**Activities:**
- Tag `v1.0` release
- Publish to PyPI
- Publish dataset to Zenodo with DOI
- Publish docs site
- Announce broadly (social, community mailing lists, DPS/PDC)

**Completion criteria:**
- All artifacts published and verified installable
- Documentation complete
- First-time-user "hello world" works end-to-end

**Target date:** Within 1 month of journal acceptance.

### 2.6 Post-launch

See [POST_LAUNCH_REVIEW.md](./POST_LAUNCH_REVIEW.md).

---

## 3. Launch Checklist

### 3.1 Pre-α → β

- [ ] All PRD functional requirements implemented
- [ ] MVP success criteria quantitatively met
- [ ] Test suite: ≥ 75% coverage, all passing
- [ ] `neo-triage doctor` passes on clean environment
- [ ] `make reproduce` completes end-to-end
- [ ] Model card complete
- [ ] API documentation complete
- [ ] Paper draft complete with placeholder figures
- [ ] Bibliography complete

### 3.2 β → Preprint

- [ ] Reviewer feedback incorporated
- [ ] Scientific claims independently verified by collaborator
- [ ] All figures final-quality
- [ ] Paper proofread by 2+ readers
- [ ] Ethical considerations acknowledged
- [ ] Data + code availability statements drafted
- [ ] Acknowledgments list final
- [ ] arXiv abstract under 1920 chars
- [ ] LaTeX compiles cleanly with target journal class

### 3.3 Preprint → Journal

- [ ] Preprint available for ≥ 2 weeks
- [ ] Feedback from arXiv community reviewed
- [ ] Cover letter drafted
- [ ] Suggested reviewers list (3-5 names)
- [ ] All co-author approvals (if any) obtained

### 3.4 Journal → OSS v1.0

- [ ] Code repo tagged `v1.0`
- [ ] CHANGELOG finalized
- [ ] PyPI package published
- [ ] Installation verified in clean environment: `pip install neo-triage`
- [ ] Zenodo dataset published with DOI
- [ ] Model checkpoints on GitHub Releases with checksums
- [ ] Documentation site live
- [ ] README prominent with "Get Started" section
- [ ] LICENSE file present (MIT)
- [ ] CITATION.cff present
- [ ] Contributing guide complete ([CONTRIBUTING.md](../CONTRIBUTING.md))

---

## 4. Launch Marketing (Modest)

This is a research paper, not a product. "Marketing" is scientific dissemination.

### 4.1 Announcement Plan

**Day of arXiv preprint:**
- Social: X/Bluesky thread summarizing the paper (~5 posts, 1 figure each)
- Submit to weekly arXiv astro-ph listings (automatic)

**Week of journal acceptance:**
- Social: acceptance announcement
- Email to PDCO / MPC / ESA NEOCC / key follow-up observers with link

**Ongoing:**
- Submit abstract to DPS (Division for Planetary Sciences) meeting
- Submit abstract to next Planetary Defense Conference
- Offer talks at relevant seminars

### 4.2 Media Policy

- Not actively seeking media coverage
- If approached, emphasize: team effort (cite PD community), not a doomsday prevention story, measured tone
- Decline interviews that request predictions of specific impact events

---

## 5. Risk Management at Launch

| Risk | Mitigation |
|------|-----------|
| Competing paper beats us to arXiv | Ship early even if scope-cut; pivot framing to our unique contributions |
| Critical error found post-preprint | Follow [INCIDENT_RESPONSE](../08-operations/INCIDENT_RESPONSE.md); v2 with erratum |
| OSS package has install bugs | Pre-release testing on 3+ clean environments (Linux/macOS, Python 3.12/3.13) |
| Dataset DOI resolution fails | Backup on IPFS; mirror on GitHub |
| User confusion on "not a production service" | Prominent README banner; docs first-page clarity |

---

## 6. Rollback Strategy

Different from traditional product rollback since we're publishing, not deploying:

- **OSS package broken:** yank on PyPI; publish patch version
- **Paper error (minor):** arXiv v2 with change log
- **Paper error (major):** journal erratum; arXiv v2; GitHub prominent notice
- **Dataset error:** Zenodo v2 with change log; retain v1 with warning

---

## 7. Success Metrics (Launch)

30 days post-OSS-release:

- [ ] ≥ 1 external install + feedback
- [ ] arXiv downloads: tracking for reference (no target)
- [ ] GitHub stars: not a primary metric
- [ ] At least 1 follow-up inquiry from planetary defense community

90 days:

- [ ] ≥ 3 external users
- [ ] 1 citation or mention in another paper
- [ ] Dataset accessed ≥ 10 times via Zenodo

6 months:

- [ ] Paper cited at least once
- [ ] Feedback incorporated into v1.1

These are aspirational — this is a niche research contribution, not a viral product.

---

## 8. What We Are NOT Doing

Clarity on scope:

- No press release
- No media tour
- No paid promotion
- No influencer outreach
- No commercial offering
- No marketing funnel
- No growth hacking

This is how serious scientific software is launched.

---

## 9. Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-04-17 | Initial plan |
