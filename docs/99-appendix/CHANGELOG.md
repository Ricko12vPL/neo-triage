# Documentation Changelog

Tracks changes to the `neo-triage` documentation itself (not the software).

Software changelog: maintained separately in `CHANGELOG.md` at the repo root.

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

---

## [Unreleased]

### Added
- Initial full documentation set (this release).

---

## [1.0] — 2026-04-17

### Added

**Top-level:**
- `README.md` — navigation hub
- `CONTRIBUTING.md` — contributor guide

**00-overview:**
- `EXECUTIVE_SUMMARY.md` — 2-page summary

**01-product:**
- `PRD.md` — Product Requirements Document

**02-design:**
- `TDD.md` — canonical Technical Design Document

**03-architecture:**
- `SYSTEM_ARCHITECTURE.md` — C4-model architecture

**04-data:**
- `DATA_MODEL.md` — table schemas
- `INGESTION.md` — data ingestion pipelines

**05-ml:**
- `MODEL_CARD.md` — Bayesian classifier specification

**06-api:**
- `API_SPEC.md` — Python API and CLI specification

**07-security:**
- `THREAT_MODEL.md` — STRIDE analysis
- `PRIVACY.md` — DPIA (GDPR-lite)
- `SECURITY_CONTROLS.md` — controls matrix

**08-operations:**
- `SLO.md` — SLIs / SLOs
- `RUNBOOK.md` — operational procedures
- `MONITORING.md` — observability specification
- `INCIDENT_RESPONSE.md` — IR playbooks

**09-testing:**
- `TEST_STRATEGY.md` — test pyramid + coverage targets

**10-launch:**
- `LAUNCH_PLAN.md` — publication and OSS launch plan
- `POST_LAUNCH_REVIEW.md` — retrospective template

**11-governance:**
- `RFC_TEMPLATE.md` — RFC format and lifecycle
- `CODE_REVIEW.md` — review standards
- `RELEASE_PROCESS.md` — versioning and release procedures

**99-appendix:**
- `GLOSSARY.md` — domain terminology
- `REFERENCES.md` — literature and data source references
- `CHANGELOG.md` — this file

---

## Conventions

**Status changes:** Document status transitions (DRAFT → IN REVIEW → APPROVED) logged in the individual document's metadata table, not here.

**Version bumps:**
- PATCH (1.0 → 1.0.1): typo, clarification, minor addition
- MINOR (1.0 → 1.1): new document, significant section
- MAJOR (1.0 → 2.0): restructure, breaking change to navigation

**Related software changes:** If documentation change accompanies a software release, cross-reference the software version.

---

## Template for New Entries

```markdown
## [X.Y] — YYYY-MM-DD

### Added
- New documents or sections

### Changed
- Modified existing content; rationale

### Deprecated
- Sections to be removed in future

### Removed
- Sections removed (explain why)

### Fixed
- Corrections to errors

### Security
- Security-relevant clarifications
```
