# RFC Template: neo-triage

| | |
|---|---|
| **Template Version** | 1.0 |
| **Last Updated** | 2026-04-17 |

Use this template for significant design decisions. Store RFCs at `docs/rfcs/RFC-NNNN-short-title.md`.

Based on the Python PEP and Rust RFC formats, adapted for a research project.

---

## When to Write an RFC

Write an RFC for:

- **Changes to public API** (breaking or significant additions)
- **New data sources** added to ingestion
- **Major architecture changes** (new components, deprecations)
- **Model architecture changes** (moving from v1 to v2)
- **Schema changes** to released datasets
- **Policy changes** (governance, security, privacy)

Don't write an RFC for:

- Bug fixes
- Small refactors
- Documentation improvements
- Internal implementation details that don't affect contracts

---

## RFC Template

Copy the following into a new file at `docs/rfcs/RFC-NNNN-short-title.md` and fill in:

```markdown
# RFC-NNNN: [Short descriptive title]

| | |
|---|---|
| **RFC Number** | NNNN (assign next available) |
| **Author(s)** | [Name] |
| **Status** | DRAFT | IN REVIEW | ACCEPTED | REJECTED | WITHDRAWN | SUPERSEDED |
| **Created** | YYYY-MM-DD |
| **Last Updated** | YYYY-MM-DD |
| **Related** | Links to related RFCs, issues, PRs |
| **Supersedes** | RFC-MMMM (if applicable) |
| **Superseded by** | RFC-OOOO (if applicable) |

---

## Abstract

One paragraph (≤ 200 words) summarizing the proposal and its rationale.

## Motivation

Why is this change needed? What problem does it solve?

- What is broken or missing today?
- Who is affected?
- What is the cost of not doing this?

Be specific; avoid hand-waving.

## Proposal

What exactly are we proposing?

Include:
- Technical details at a level sufficient for implementation
- Code sketches, API signatures, schemas as appropriate
- Diagrams if helpful (Mermaid preferred)

## Detailed Design

Deeper technical specification:

- Data structures
- Algorithms
- API contracts
- Migration path (if this breaks existing behavior)
- Backward compatibility considerations

## Rationale

Why this proposal over alternatives?

### Alternatives Considered

For each alternative:

**Alternative 1: [Name]**
- Description: ...
- Pros: ...
- Cons: ...
- Why rejected: ...

**Alternative 2: [Name]**
- ...

## Impact

### On Users
- What changes for existing users?
- Migration steps required?
- Deprecation notices needed?

### On Developers
- What contributor workflow changes?
- What documentation needs to update?

### On Performance
- Benchmarks if applicable
- Expected latency/throughput impact

### On Scientific Validity
- Does this affect any claims in published papers?
- Does this require re-validation of the model?

## Security & Privacy Considerations

- New attack surface introduced?
- New personal data processed?
- See [THREAT_MODEL.md](../07-security/THREAT_MODEL.md) for patterns.

## Implementation Plan

Phased rollout:

| Phase | Description | Deliverable | Target |
|-------|-------------|-------------|--------|
| 1 | | | |
| 2 | | | |

## Testing Strategy

How will we verify this works?

- Unit tests for: ...
- Integration tests for: ...
- Migration tests: ...
- Reproducibility impact: ...

## Rollout / Migration

- Feature flag strategy (if applicable)
- Default-off vs default-on
- Deprecation period for old behavior
- Communication plan

## Open Questions

- OQ-1: ...
- OQ-2: ...

These are questions the RFC does NOT yet answer, left for discussion.

## Decision Log

Track decisions made during review:

| Date | Decision | Rationale |
|------|----------|-----------|
| YYYY-MM-DD | | |

## References

- Papers, prior art, related discussions

## Appendix

Any long-form content not essential to the main proposal.
```

---

## RFC Lifecycle

```mermaid
stateDiagram-v2
    [*] --> DRAFT
    DRAFT --> IN_REVIEW: Author submits for review
    IN_REVIEW --> DRAFT: Revisions requested
    IN_REVIEW --> ACCEPTED: Approved
    IN_REVIEW --> REJECTED: Declined with rationale
    DRAFT --> WITHDRAWN: Author withdraws
    ACCEPTED --> SUPERSEDED: Newer RFC replaces
    ACCEPTED --> [*]: Implemented / closed
```

### Status Definitions

| Status | Meaning |
|--------|---------|
| **DRAFT** | Being written; not yet ready for review |
| **IN REVIEW** | Open for feedback; author actively incorporating |
| **ACCEPTED** | Approved; implementation can proceed |
| **REJECTED** | Explicitly declined; preserved for historical record |
| **WITHDRAWN** | Author pulled back; different from rejected |
| **SUPERSEDED** | Replaced by a later RFC |

---

## Review Process

### For v1 (single-maintainer)

1. Author writes RFC in DRAFT
2. Author marks IN REVIEW
3. Author solicits feedback from ≥ 1 external reviewer where possible
4. Author self-reviews for ≥ 24h before ACCEPTED
5. If accepted, link from implementation PR

This is lightweight by design.

### For v2 (community model, if adopted)

1. Author writes RFC in DRAFT, opens PR
2. GitHub Discussions thread for public comment
3. 2-week minimum open review window
4. ≥ 2 maintainer approvals required
5. Maintainer team marks ACCEPTED or REJECTED with rationale

---

## Conventions

- **RFC numbering:** sequential (0001, 0002, ...); no gaps for rejected/withdrawn
- **File naming:** `RFC-0001-short-descriptive-title.md`
- **Branch naming:** `rfc/0001-short-title`
- **PR title:** `RFC-0001: Short title`
- **Length:** Short is good. 2-5 pages typical. Brevity > comprehensiveness.

---

## Example RFCs (aspirational; to be written)

- `RFC-0001` — Initial architecture lock-in
- `RFC-0002` — Feature set versioning scheme
- `RFC-0003` — Adding NEO Surveyor data source (v2)
- `RFC-0004` — Model architecture change for LSST-era retraining
- `RFC-0005` — Real-time API surface

---

## Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-04-17 | Initial template |
