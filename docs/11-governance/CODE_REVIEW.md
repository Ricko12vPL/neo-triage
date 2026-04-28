# Code Review Standards: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |

Standards for code review. Adapted from Google's engineering practices and FAANG general norms. v1 is largely self-review; these standards are binding for v2 community contributions.

---

## 1. Review Philosophy

Three principles:

1. **Make it easier to change than to get right first time.** Review catches structural issues; perfection on day one is impossible.
2. **Be kind, be direct.** Technical feedback is not personal. Aim for the best version of the code, not the version closest to the reviewer's taste.
3. **Scientific correctness > style.** Stylistic preferences yield to actual bugs and scientific validity.

---

## 2. What Reviewers Look For

### 2.1 Correctness

- Does the code do what the PR claims?
- Are there logical errors, off-by-one issues, race conditions?
- Are edge cases handled (nulls, empty lists, extremes)?
- Do the tests actually verify the claimed behavior?

### 2.2 Scientific Validity (this project's distinctive)

- Is the statistical method appropriate?
- Are assumptions stated?
- Are units consistent?
- Are time zones and epochs correct?
- Do numerical results pass sanity checks?

### 2.3 Design

- Does this belong here architecturally?
- Does it match existing patterns in the codebase?
- Is the abstraction level right (not too fine, not too coarse)?
- Are interfaces clean?
- Is state minimal?

### 2.4 Testing

- Unit tests present for new logic
- Integration tests if crossing modules
- Tests actually test the behavior, not the implementation
- No flaky tests introduced

### 2.5 Documentation

- Docstrings on public functions
- Comments explain *why*, not *what*
- User-facing changes reflected in docs
- Relevant docs (PRD/TDD/etc.) updated if architecture changes

### 2.6 Performance

- Obvious O(n²) or worse problems in hot paths?
- Memory allocations sensible?
- Polars operations using lazy evaluation where possible?

### 2.7 Security

- Inputs validated?
- Secrets not hardcoded?
- No pickle / no eval / no shell injection?

### 2.8 Readability

- Variable names express intent
- Function names are verbs describing what they do
- File/module layout makes sense
- Formatting is consistent (`ruff format`)

---

## 3. What Authors Should Do

### 3.1 Before Requesting Review

- [ ] Self-review your own diff (common issues caught here)
- [ ] CI passing locally
- [ ] PR description explains: what, why, how tested
- [ ] Linked to relevant issue/RFC
- [ ] Scoped: one logical change per PR

### 3.2 PR Description Template

```markdown
## What
One-sentence summary.

## Why
Motivation / problem this solves. Link to issue or RFC if applicable.

## How
Brief description of the approach. Key decisions made.

## Testing
How did you verify this works? New tests added?

## Risks / Open questions
Anything the reviewer should pay special attention to?

## Checklist
- [ ] Tests added/updated
- [ ] Docs updated
- [ ] CHANGELOG entry (for user-facing)
- [ ] Breaking change? If yes: migration path documented
```

### 3.3 Size Guidance

Keep PRs small:

- **Ideal:** < 200 lines changed
- **Acceptable:** < 500 lines
- **Needs justification:** > 500 lines (split if possible)
- **Exception:** Pure data/config files; pure generated code

Large feature → split into multiple small PRs behind a feature flag.

### 3.4 Responding to Feedback

- Assume good intent
- Engage directly with technical points
- Push back when you disagree (with reasoning)
- Small editorial suggestions: accept and move on
- If unsure: ask for clarification, don't just comply

---

## 4. Conventions

### 4.1 Comment Prefixes

Use prefixes for clarity:

- **NIT:** Minor stylistic/preference; author may ignore
- **Q:** Question, not necessarily a request for change
- **ISSUE:** Something that should be addressed before merge
- **BLOCKER:** Must be resolved before approval
- **SUGGESTION:** Alternative approach for consideration
- **PRAISE:** Something worth noting as well-done

Example: `NIT: consider renaming this variable to make intent clearer`

### 4.2 Approvals

- **LGTM (Looks Good To Me):** Approved; may have NITs
- **LGTM with suggestions:** Approved; author's discretion on remaining items
- **Needs changes:** Do not merge yet; explicit blockers listed
- **Request discussion:** Not an approval; needs conversation

### 4.3 Merging

For v1 (single maintainer):
- Squash-merge from PR branch to main
- PR title becomes commit message
- Tag breaking changes with `!` in conventional commits

For v2 (community):
- 1 maintainer approval required for minor changes
- 2 maintainer approvals for significant changes
- RFC required for public API / architecture changes

---

## 5. Scientific Code Specific

Research software has unique concerns:

### 5.1 Reproducibility

- Any new randomness introduces seeding controls
- Floating-point comparisons use tolerances, not equality
- File paths don't assume local conventions

### 5.2 Validation

- New scientific claims require accompanying validation code
- "I ran it and it looked right" is not sufficient
- Edge cases in scientific data (e.g., negative magnitudes, circular orbits) should be tested

### 5.3 Numerical Stability

- Avoid `np.log(p)` without clipping (log(0) = -inf)
- Prefer `logsumexp` over log-of-sums
- Document numerical preconditions

### 5.4 Unit Handling

- SI units preferred; document if not
- Include units in variable names when ambiguous: `distance_au`, `time_seconds`
- Use `astropy.units` for unit arithmetic where justified

---

## 6. Anti-Patterns

Flag these aggressively:

- **Pickle for persisted artifacts.** Use safetensors/Parquet/JSON.
- **`from module import *`.** Explicit imports.
- **Bare `except:`.** Catch specific exceptions.
- **Mutable default arguments.** `def f(x=[])` — no.
- **Hardcoded paths.** Use `Path` + config.
- **Magic numbers.** Name them as constants.
- **Commented-out code.** Delete or add TODO with issue link.
- **TODO without ownership / issue.** `# TODO(issue #42): ...`
- **Warnings silenced.** Understand then fix; don't mask.

---

## 7. Tooling

Automated checks (must pass before review):

- `ruff check` — linting
- `ruff format --check` — formatting
- `mypy` — type checking
- `pytest` — test suite
- `pip-audit` — dependency vulnerabilities
- Coverage must not regress

Run all via `make check` or `pre-commit run --all-files`.

---

## 8. Review SLA

For v1 (single maintainer):
- Self-review: complete before marking PR ready
- Optional external review: 7-day turnaround target

For v2:
- First response within 48h for small PRs, 72h for large
- Full review within 7 days

---

## 9. Resolving Disagreements

1. Engage on the technical merits in-PR
2. If unresolved, escalate to RFC process
3. If still unresolved, defer to project maintainer

---

## 10. Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-04-17 | Initial standards |
