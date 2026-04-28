# Changelog

All notable changes to neo-triage will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Per ADR-009, code and model versions are versioned independently. This file
tracks code releases.

---

## [Unreleased]

### Added
- Phase 1 work in progress (see `docs/02-phase1-roadmap.md`)

---

## [0.0.1] — 2026-04-27

### Added
- Initial repository scaffold
- 35-document specification copied from `neo-triage-docs/` (2026-04-17)
- `Connector` ABC base class with fetch → parse → validate → store → manifest contract
- First connector implementation: `JplSbdbConnector` (NASA JPL Small-Body Database)
- Test suite scaffold (unit + integration + property structure)
- GitHub Actions CI workflow (lint with ruff + mypy, test with pytest, docs build)
- `pyproject.toml` with full dependency declaration per TDD §6
- ADR-011 (decision to pursue full papers project from 17.04 docs)
- Phase 1 detailed roadmap (Apr 27 — June 28, 2026)
- Reality check protocol (weekly + monthly + scope-cut rules)
- Gap analysis vs hackathon submission

### Project meta
- Repository made public
- MIT license
- README emphasizes pre-alpha status and research scope

---

## Hackathon submission reference

The hackathon submission (Anthropic × Cerebral Valley "Built with Opus 4.7",
April 21–26, 2026) lives in a separate repository:
[neo-triage-hack](https://github.com/Ricko12vPL/neo-triage-hack).

That codebase will not be modified going forward. This repository pursues
a different architecture (pure Bayesian, batch/offline, no LLM dependency)
per the original 35-document specification.
