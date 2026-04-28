# Threat Model: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Reviewers** | TBD |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |
| **Methodology** | STRIDE + data-flow analysis |

---

## 1. Scope & Assumptions

### 1.1 In Scope

- `neo-triage` codebase and artifacts
- Data ingestion pipelines consuming external public APIs
- Model training and serving components
- Published artifacts (paper, dataset, OSS package)

### 1.2 Out of Scope

- Security of external services (MPC, JPL, NASA) — we assume their controls
- Physical security of developer workstations
- Third-party Python package supply chain (addressed separately in dependency audit)
- End-user deployments of the OSS package

### 1.3 Assumptions

- **A-1:** All ingested data is public scientific data; no confidentiality requirements
- **A-2:** Single-developer project with no multi-tenant production deployment
- **A-3:** Integrity of outputs matters (incorrect rankings could misdirect observations)
- **A-4:** Availability is not safety-critical in v1 (no 24/7 SLA)

---

## 2. Data Classification

| Data Category | Sensitivity | Integrity Criticality | Availability Criticality |
|---------------|-------------|----------------------|--------------------------|
| Raw MPC/JPL data | Public | Medium | Medium |
| NASA API key | Private | Low | Low |
| Model checkpoints | Public (released) | High | Medium |
| Training data | Public | High | Medium |
| Paper manuscripts | Private (pre-publication) | High | Medium |
| Derived rankings | Public | High | Medium |

---

## 3. Assets

| ID | Asset | Location |
|----|-------|----------|
| A-01 | Source code | GitHub repo |
| A-02 | Published model artifacts | GitHub Releases / Zenodo |
| A-03 | Dataset releases | Zenodo |
| A-04 | Paper manuscript (pre-publication) | Local filesystem + Overleaf |
| A-05 | NASA API key | `.env` (local) / GitHub Actions Secrets |
| A-06 | Local workstation + data | Developer machine |
| A-07 | Docker image | Docker Hub / GHCR |

---

## 4. Trust Boundaries

```mermaid
flowchart LR
    subgraph TRUSTED["Trust Zone: Developer Workstation"]
        CODE[Source code]
        LOCAL_DATA[Local data lakehouse]
        MODEL[Model artifacts]
        KEY[NASA API key]
    end
    
    subgraph EXTERNAL["Untrusted: External Internet"]
        MPC[MPC APIs]
        JPL[JPL APIs]
        NASA[NASA DONKI]
        NOAA[NOAA SWPC]
        PYPI[PyPI]
        GITHUB[GitHub]
    end
    
    subgraph PUBLIC["Public: Released Artifacts"]
        PAPER[Paper / arXiv]
        OSS[OSS Package]
        DATASET[Dataset on Zenodo]
    end
    
    EXTERNAL -->|TB1: HTTPS ingress| TRUSTED
    TRUSTED -->|TB2: Publish| PUBLIC
    PYPI -->|TB3: pip install| TRUSTED
    GITHUB -->|TB4: git clone| TRUSTED
    
    style TRUSTED fill:#cce5ff
    style EXTERNAL fill:#ffcccc
    style PUBLIC fill:#ccffcc
```

**Trust Boundaries:**
- **TB1:** External HTTPS → ingestion (primary attack surface for data poisoning)
- **TB2:** Developer → Public release (integrity of what we publish)
- **TB3:** PyPI → local install (supply chain)
- **TB4:** GitHub → local (supply chain)

---

## 5. STRIDE Analysis

STRIDE = Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege.

### 5.1 Spoofing

| ID | Threat | Likelihood | Impact | Mitigation |
|----|--------|-----------|--------|-----------|
| S-1 | Adversary spoofs MPC/JPL API responses (e.g., DNS hijack, MITM on unencrypted channels) | Low | High (poisoned training data) | All sources accessed via HTTPS with TLS cert validation; no HTTP fallback |
| S-2 | Adversary impersonates author on GitHub/arXiv to publish modified artifacts | Low | High | 2FA on GitHub; arXiv account with strong password; signed commits |
| S-3 | Adversary impersonates OSS package on PyPI (typosquatting) | Medium | Medium | Claim `neo-triage` name; pin package versions; checksum verification |

### 5.2 Tampering

| ID | Threat | Likelihood | Impact | Mitigation |
|----|--------|-----------|--------|-----------|
| T-1 | Data poisoning — adversary submits fake observations to MPC that propagate to our training data | Low | Medium | MPC has own vetting; our model is robust to small fractions of label noise; monitor for distributional drift |
| T-2 | Checkpoint tampering — downstream user receives modified model weights | Low | High | SHA-256 checksums published with model releases; GPG-signed releases |
| T-3 | Dependency tampering — malicious upstream package | Medium | High | Pin exact versions; `pip audit` in CI; limit unnecessary dependencies |
| T-4 | Local data tampering (unauthorized modification of data/) | Low | Medium | OS filesystem permissions; provenance manifests detect mismatches |
| T-5 | Paper manipulation by co-author / reviewer | Low | Medium | Overleaf version history; git-tracked LaTeX source |

### 5.3 Repudiation

| ID | Threat | Likelihood | Impact | Mitigation |
|----|--------|-----------|--------|-----------|
| R-1 | User claims a ranking was not produced (e.g., for post-hoc blame in missed detection) | Low | Low | Every ranking has timestamp + git commit + model version + data version in metadata; irrefutable provenance |
| R-2 | Disputed authorship of contributions | Low | Low | Git commits are authenticated; CONTRIBUTING.md clarifies attribution |

### 5.4 Information Disclosure

| ID | Threat | Likelihood | Impact | Mitigation |
|----|--------|-----------|--------|-----------|
| ID-1 | NASA API key leaked to public repo | Medium | Low (easily rotated) | `.gitignore` covers `.env`; pre-commit hook with `detect-secrets`; GitHub secret scanning |
| ID-2 | Pre-publication paper leaked | Low | Medium (scooping risk) | Private repo until publication; access controls on Overleaf |
| ID-3 | Unpublished model checkpoints leaked before peer review | Low | Low | Same as ID-2 |
| ID-4 | PII in user error reports / logs | Low | Low | Logs don't contain user data; no user accounts in v1 |

### 5.5 Denial of Service

| ID | Threat | Likelihood | Impact | Mitigation |
|----|--------|-----------|--------|-----------|
| DoS-1 | External API (MPC/JPL/NASA) unavailable | Medium | Medium | Cached historical data in local lakehouse; degraded mode with last-known snapshots; retry with backoff |
| DoS-2 | Adversary rate-limits us out of NASA API by flooding our key | Very Low | Low | NASA key is private; rotate if compromised |
| DoS-3 | Compute exhaustion (local or cloud) during training | Low | Low | Checkpointing; resume capability; GCP/AWS budget alarms |
| DoS-4 | Disk full during ingestion | Low | Low | Preflight check in `doctor`; monitoring |

### 5.6 Elevation of Privilege

| ID | Threat | Likelihood | Impact | Mitigation |
|----|--------|-----------|--------|-----------|
| EoP-1 | Pickle deserialization RCE in downstream user's environment loading our model | Low | High | Use safetensors / JSON / Parquet for persisted artifacts; never pickle; document clearly |
| EoP-2 | LaTeX injection via malicious data in auto-generated tables | Very Low | Low | LaTeX escape all ingested values in paper templates |
| EoP-3 | Path traversal in CLI file arguments | Low | Low | Use `pathlib.Path.resolve()`; reject paths outside declared working dir |

---

## 6. Attack Surface Summary

**Primary attack surface:** Supply chain (TB3) — malicious PyPI packages.

**Secondary:** External API integrity (TB1) — spoofed upstream data.

**Tertiary:** Downstream consumer risk — users loading our artifacts.

---

## 7. Security Controls

Mapped to threats above. Full matrix: [SECURITY_CONTROLS.md](./SECURITY_CONTROLS.md).

### 7.1 Preventive Controls

- **C-P-1:** HTTPS-only for all external sources (TLS 1.2+, cert validation)
- **C-P-2:** Pinned dependency versions with hash verification
- **C-P-3:** Pre-commit hooks (ruff, detect-secrets, mypy)
- **C-P-4:** GitHub branch protection on `main` (no direct pushes; require PR)
- **C-P-5:** 2FA required on GitHub / PyPI / Zenodo accounts
- **C-P-6:** No `pickle` in persisted artifacts (use safetensors / Parquet / JSON)
- **C-P-7:** Input validation on all CLI and API entry points
- **C-P-8:** Secrets only in env vars; never in code or config

### 7.2 Detective Controls

- **C-D-1:** Provenance manifests with SHA-256 detect tampered data
- **C-D-2:** `pip audit` in CI flags known vulnerable dependencies
- **C-D-3:** GitHub secret scanning enabled
- **C-D-4:** Model drift monitoring detects distribution shift (supply-chain symptom)
- **C-D-5:** `ruff` lint catches common bug patterns

### 7.3 Responsive Controls

- **C-R-1:** Documented key rotation procedure (NASA API key)
- **C-R-2:** Incident response playbook ([INCIDENT_RESPONSE.md](../08-operations/INCIDENT_RESPONSE.md))
- **C-R-3:** Erratum / correction procedure for published artifacts

---

## 8. Residual Risks

Explicitly accepted:

- **RR-1:** Undetected data poisoning in MPC upstream. We trust MPC's vetting.
- **RR-2:** Zero-day in a transitive dependency. Mitigated by pinning + monitoring, but not eliminable.
- **RR-3:** State-level adversary with resources beyond our threat model. Planetary defense data is public; no target for such adversaries.

---

## 9. Compliance Considerations

- **ITAR/EAR:** NEO data and methods are non-sensitive; no export restrictions.
- **GDPR:** No personal data processed. See [PRIVACY.md](./PRIVACY.md).
- **NASA data policy:** We comply with public data reuse terms (attribution, no implied endorsement).

---

## 10. Review Cadence

- Threat model reviewed on major version changes
- After any security incident
- Annually at minimum

---

## 11. Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-04-17 | Initial STRIDE analysis |
