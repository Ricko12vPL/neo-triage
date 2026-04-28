# Incident Response: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |

Procedures for responding to incidents. v1 is research software with no customer SLA; this is adapted from operational IR playbooks.

---

## 1. What Counts as an Incident

An incident is any of:

- **Scientific integrity:** Discovered error in published results, model, or dataset
- **Security:** Suspected compromise of secrets, artifacts, or accounts
- **Reproducibility:** `make reproduce` fails on a tagged release
- **Data integrity:** Corruption detected in local or published data
- **Major availability:** External API outage > 24h blocking work

Routine bugs, feature gaps, typos, and expected failures are **not** incidents — use normal issue tracking.

---

## 2. Severity Classification

| Level | Definition | Examples | Response SLA |
|-------|-----------|----------|--------------|
| **SEV-1** | Public-facing scientific error; security compromise; major data integrity issue | Paper conclusion wrong due to bug; API key leaked; corrupted published dataset | Immediate |
| **SEV-2** | Reproduction broken; significant internal issue | `make reproduce` failing; major calibration drift detected | 48 hours |
| **SEV-3** | Minor public-facing issue; workaround exists | Typo in published figure; documentation error | 1 week |

---

## 3. Incident Lifecycle

```mermaid
flowchart LR
    A[Detect] --> B[Triage]
    B --> C{Incident?}
    C -->|Yes| D[Declare + classify]
    C -->|No| Z[Handle as issue]
    D --> E[Investigate]
    E --> F[Mitigate]
    F --> G[Communicate]
    G --> H[Resolve]
    H --> I[Post-mortem]
    I --> J[Follow-ups]
```

### 3.1 Detect

Sources of detection:
- Automated: CI failure, validation alert, calibration monitor
- Manual: Self-review, user report, reviewer feedback
- External: Security researcher report, data source change

### 3.2 Triage

Within minutes:
- Is this real? (reproducible, not a flake)
- Is data corrupted or process failed?
- Does it affect published artifacts?
- Severity level?

### 3.3 Declare

For SEV-1 / SEV-2:
1. Create `incidents/IR-YYYY-NNN.md` file
2. Start incident log (see template below)
3. Stop any in-progress releases

For SEV-3:
1. GitHub issue labeled `incident`
2. Normal prioritization

### 3.4 Investigate

- Reproduce the issue
- Capture evidence (logs, versions, checksums)
- Identify root cause
- Identify scope (what else is affected?)

### 3.5 Mitigate

Short-term fixes:
- Rollback to last-known-good model/data version
- Revoke leaked credentials immediately
- Unpublish affected artifact if severity warrants (paper erratum; remove from Zenodo; yank PyPI release)

### 3.6 Communicate

Based on severity:

**SEV-1 public-facing:**
- arXiv v2 with corrections (if paper)
- GitHub Release notice
- Email known users
- Journal erratum process (if published)

**SEV-1 security:**
- See [SECURITY_CONTROLS §3.3](../07-security/SECURITY_CONTROLS.md#33-vulnerability-disclosure)
- Coordinate with reporter
- Public advisory once patched (unless reporter requests otherwise)

**SEV-2 internal:**
- Note in next changelog
- Notify close collaborators if relevant

### 3.7 Resolve

Close when:
- Root cause understood
- Fix deployed
- Users notified (if public-facing)
- Documentation updated

### 3.8 Post-mortem

Within 1 week for SEV-1, 2 weeks for SEV-2.

Template: §6 below.

---

## 4. Specific Playbooks

### 4.1 Credential Compromise

**Symptoms:** NASA key showing up in logs/repos; unexpected API rate limit hits; unknown IP activity.

**Actions (in order):**
1. Revoke key at api.nasa.gov **immediately**
2. Generate new key
3. Update `.env` locally
4. Update GitHub Actions secrets
5. `git filter-branch` or BFG if key ever committed — rewrite history
6. Force-push rewritten history (coordinate if others have clones)
7. Investigate how it leaked
8. Post-mortem

### 4.2 Corrupted Published Artifact

**Symptoms:** User reports checksum mismatch; re-download reveals differences; SHA-256 doesn't match manifest.

**Actions:**
1. Verify: download your own copy, compute SHA-256
2. Compare against source (Zenodo/GitHub Releases)
3. If corrupted on-host: unpublish, republish from known-good copy
4. If corrupted at source: contact host; update manifest with note
5. Notify users via release notes

### 4.3 Scientific Error in Paper

**Symptoms:** Re-reviewing code reveals bug affecting reported result; independent reviewer finds discrepancy.

**Actions:**
1. Confirm the bug — reproduce in isolation
2. Re-run affected analyses with fix
3. Compare to published results; determine if conclusions change
4. If conclusions change materially:
   - Prepare arXiv v2 with erratum note
   - Contact journal for erratum
   - Update OSS repo with fix + release note
5. If conclusions unchanged (e.g., a typo in reported number):
   - Note in supplementary corrections
   - Release note mentions

### 4.4 Data Source Format Change

**Symptoms:** Ingestion validation failing after MPC/JPL update.

**Actions:**
1. Check source release notes
2. Review parser: does format change require update?
3. Update parser + validation in a branch
4. Test against fixture + live data
5. Merge; tag minor release

### 4.5 Reproducibility Regression

**Symptoms:** `make reproduce` on tagged release fails on fresh machine.

**Actions:**
1. Reproduce failure — is it deterministic or a flake?
2. Is root cause in code, data, or environment?
3. If code/data: back-port fix; release patch (v1.0.1)
4. If environment (e.g., upstream dep broke): pin dep version; release patch
5. Update CI to catch this class of issue

---

## 5. Incident Log Template

Create `incidents/IR-YYYY-NNN.md`:

```markdown
# Incident IR-2026-001

**Status:** OPEN | INVESTIGATING | MITIGATED | RESOLVED
**Severity:** SEV-1 | SEV-2 | SEV-3
**Start:** 2026-04-17T10:23Z
**Declared:** 2026-04-17T10:45Z
**Resolved:** —
**Owner:** Kacper Saks

## Summary
One-line description.

## Impact
- What / who is affected
- Scope and magnitude

## Timeline
- 10:23 — first detected (how)
- 10:30 — triaged
- 10:45 — declared; investigation begins
- 11:15 — root cause identified
- 11:40 — mitigation deployed
- 12:10 — verified fixed
- 12:30 — resolved

## Root Cause
What actually caused it.

## Mitigation
What fixed it.

## Remediation / Follow-ups
Items for post-mortem.
```

---

## 6. Post-Mortem Template

Blameless; focuses on systems/processes, not individuals.

```markdown
# Post-Mortem: IR-2026-001

**Incident:** [link]
**Severity:** SEV-1
**Duration:** 2h 7min
**Date:** 2026-04-17
**Author:** Kacper Saks

## Summary
What happened, 2-3 sentences.

## Impact
Quantified where possible:
- N users affected
- M downloads of corrupted artifact
- Paper claim X affected

## Root Cause (Five Whys)
1. Why did X happen?
2. Why did that happen?
3. ...
4. ...
5. Underlying cause.

## What Went Well
- Detection time: 7 minutes (good)
- Fix verification: thorough
- ...

## What Went Wrong
- No validation catching this class of error
- Documentation unclear about Y
- ...

## Where We Got Lucky
- User noticed before wider distribution
- ...

## Action Items

| # | Action | Owner | Priority | Status |
|---|--------|-------|----------|--------|
| 1 | Add validation for X | Author | P1 | Open |
| 2 | Document procedure Y | Author | P2 | Open |

## Lessons Learned
- ...

## Appendix: Timeline (detailed)
- 10:23:04 — ...
```

---

## 7. Post-Mortem Cadence

- SEV-1 post-mortems: MUST be done within 1 week
- SEV-2 post-mortems: SHOULD be done within 2 weeks
- Action items tracked in GitHub issues labeled `post-mortem-action`
- Review action item completion monthly

---

## 8. Communications Templates

### 8.1 Public Incident Notice

```
TITLE: Correction / Advisory: [brief description]

On [date], we discovered [what] affecting [what artifact/version].

IMPACT:
[Specifics]

MITIGATION:
[What we've done]

IF YOU ARE AFFECTED:
[What users should do]

We apologize for the inconvenience. A full post-mortem will be published
at [location] within [timeframe].

Contact: [email] for questions.
```

### 8.2 Erratum for Published Paper

```
ERRATUM: [Paper title], arXiv:YYMM.NNNNN

An error was identified in [section] affecting [result]. After correction:

BEFORE: [reported value]
AFTER:  [corrected value]

Effect on conclusions: [unchanged | minor | material]

Corrected version available at arXiv v2.

The authors thank [reporter] for identifying this issue.
```

---

## 9. Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-04-17 | Initial IR procedures |
