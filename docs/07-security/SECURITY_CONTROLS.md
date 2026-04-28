# Security Controls: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |

Controls matrix mapped to threats in [THREAT_MODEL.md](./THREAT_MODEL.md).

---

## 1. Control Catalog

### 1.1 Identity & Access

| Control | Description | Threats Mitigated | Status |
|---------|-------------|-------------------|--------|
| IA-1 | GitHub 2FA mandatory for author | S-2, T-2 | ✅ Implemented |
| IA-2 | PyPI 2FA for package publishing | S-3, T-3 | ⬜ At release |
| IA-3 | Zenodo 2FA for dataset publishing | T-2 | ⬜ At release |
| IA-4 | Signed git commits (GPG) | S-2, R-2 | ⬜ Planned |
| IA-5 | GitHub branch protection on `main` | T-1, T-2 | ⬜ Planned |

### 1.2 Secrets Management

| Control | Description | Threats Mitigated | Status |
|---------|-------------|-------------------|--------|
| SM-1 | `.env` in `.gitignore` | ID-1 | ✅ Implemented |
| SM-2 | `detect-secrets` pre-commit hook | ID-1 | ⬜ Planned |
| SM-3 | GitHub secret scanning enabled | ID-1 | ⬜ Planned |
| SM-4 | NASA API key stored as env var only | ID-1 | ✅ Implemented |
| SM-5 | Documented key rotation procedure | — | ✅ In this doc (§3.1) |

### 1.3 Input Validation

| Control | Description | Threats Mitigated | Status |
|---------|-------------|-------------------|--------|
| IV-1 | All HTTPS responses validated against schema before use | T-1 | Planned per [INGESTION.md](../04-data/INGESTION.md) |
| IV-2 | TLS 1.2+ required; certificate validation enforced | S-1 | ✅ Default in `requests` library |
| IV-3 | No HTTP fallback allowed | S-1 | ✅ Code enforced |
| IV-4 | CLI path arguments resolved and bounded | EoP-3 | Planned |
| IV-5 | LaTeX escaping in auto-generated tables | EoP-2 | Planned |

### 1.4 Supply Chain

| Control | Description | Threats Mitigated | Status |
|---------|-------------|-------------------|--------|
| SC-1 | `requirements.txt` with exact pinned versions | T-3 | ✅ At first freeze |
| SC-2 | `uv` or `pip-tools` for reproducible installs | T-3 | ⬜ Planned |
| SC-3 | `pip-audit` in CI catches CVEs | T-3 | ⬜ Planned |
| SC-4 | Hash-based integrity in requirements (`--hash=`) | T-3 | ⬜ Planned |
| SC-5 | Minimize transitive dependencies; audit additions | T-3 | ✅ Ongoing practice |
| SC-6 | SBOM (Software Bill of Materials) published with releases | T-3 | ⬜ At release |

### 1.5 Artifact Integrity

| Control | Description | Threats Mitigated | Status |
|---------|-------------|-------------------|--------|
| AI-1 | SHA-256 checksums published for all releases | T-2 | ⬜ At release |
| AI-2 | Releases GPG-signed | T-2, S-2 | ⬜ Planned |
| AI-3 | Model artifacts use safetensors / Parquet / JSON (no pickle) | EoP-1 | ✅ Architectural decision |
| AI-4 | Provenance manifests on all ingested data | T-4, R-1 | Planned per [INGESTION.md](../04-data/INGESTION.md) |
| AI-5 | Zenodo DOI for dataset releases | T-2, R-2 | ⬜ At release |

### 1.6 Detection & Monitoring

| Control | Description | Threats Mitigated | Status |
|---------|-------------|-------------------|--------|
| DM-1 | Pre-commit hooks: ruff, mypy, detect-secrets | T-3, ID-1 | ⬜ Planned |
| DM-2 | CI runs full test suite on every PR | — | ⬜ Planned |
| DM-3 | Data quality checks on every ingestion | T-1, T-4 | Planned |
| DM-4 | Model drift monitoring on new predictions | T-1 (downstream symptom) | Planned |
| DM-5 | `doctor` command checks environment | DoS-3, DoS-4 | Planned per [API_SPEC.md](../06-api/API_SPEC.md) |

### 1.7 Response

| Control | Description | Reference |
|---------|-------------|-----------|
| RE-1 | Incident response playbook | [INCIDENT_RESPONSE.md](../08-operations/INCIDENT_RESPONSE.md) |
| RE-2 | Key rotation procedure | §3.1 below |
| RE-3 | Erratum procedure for published artifacts | §3.2 below |
| RE-4 | Vulnerability disclosure policy | §3.3 below |

---

## 2. OWASP Top 10 Mapping (Research Context)

| OWASP 2021 | Applicable? | Mitigation |
|------------|-------------|-----------|
| A01 Broken Access Control | No (no access control surface) | N/A |
| A02 Cryptographic Failures | Partial — TLS for external | IV-2, IV-3 |
| A03 Injection | Low — LaTeX & CLI only | IV-4, IV-5 |
| A04 Insecure Design | Addressed in threat model | Overall design review |
| A05 Security Misconfiguration | Workstation OS | Developer hardening |
| A06 Vulnerable/Outdated Components | Primary risk | SC-1 through SC-6 |
| A07 ID/Auth Failures | Limited surface | IA-1 through IA-5 |
| A08 Software & Data Integrity | Key risk for releases | AI-1 through AI-5 |
| A09 Security Logging | Minimal need in v1 | Logs for debugging only |
| A10 SSRF | N/A (we're the client, not server) | — |

---

## 3. Procedures

### 3.1 NASA API Key Rotation

If compromise suspected:

1. Log into NASA API portal; revoke the current key
2. Generate new key
3. Update local `.env`: `NASA_API_KEY=new_value`
4. Update GitHub Actions secret if used in CI
5. Verify with `neo-triage doctor`
6. Document the rotation in `operations/rotations.log`

**Expected duration:** 15 minutes.

### 3.2 Erratum / Correction for Published Artifacts

If an error is discovered in a published artifact:

**Severity 1 (scientific error affecting conclusions):**
1. Contact journal for published erratum
2. Update arXiv with v2 + change log
3. Release new tagged OSS version with fix
4. Publish correction note on GitHub repo front page
5. Email known users (if any)

**Severity 2 (minor fix, results unchanged):**
1. Update arXiv with v2 + change log
2. Include note in next OSS version changelog

**Severity 3 (typo, cosmetic):**
1. Included in next release changelog

### 3.3 Vulnerability Disclosure

For security issues in `neo-triage`:

- **Reporting:** Email to author (address in GitHub repo); subject line "SECURITY: neo-triage"
- **Response SLA (best effort):** Acknowledgment within 7 days; patch within 90 days for confirmed issues
- **Disclosure:** Coordinated — reporter credited unless anonymity requested
- **Scope:** Code, released artifacts, infrastructure. Out of scope: issues in upstream dependencies (report to them).

For security issues in upstream sources (MPC/JPL/NASA APIs), report directly to those organizations.

---

## 4. Audit Log

| Date | Event | Notes |
|------|-------|-------|
| 2026-04-17 | Initial controls matrix | v1.0 draft |
