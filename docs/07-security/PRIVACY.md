# Privacy Review (DPIA): neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |
| **Regulatory Scope** | GDPR (project author is EU-based) |

This document is a Data Protection Impact Assessment (DPIA) per GDPR Art. 35, adapted for a research project with minimal personal data processing.

---

## 1. Project Overview

`neo-triage` processes public astronomical data to produce follow-up observation prioritizations for Near-Earth Objects. See [PRD](../01-product/PRD.md) for full context.

---

## 2. Personal Data Inventory

### 2.1 Data Processed

| Data | Personal? | Source | Lawful Basis | Retention |
|------|-----------|--------|--------------|-----------|
| Asteroid observations (obs80 format) | **Contains observer names** | MPC (already public) | Legitimate interest (Art. 6(1)(f)) — scientific research; data is already published | Indefinite (public record) |
| Observatory codes | No (organizational) | MPC | N/A | Indefinite |
| NEO orbital parameters | No | JPL | N/A | Indefinite |
| Author's own identity (GitHub, arXiv, email) | Yes (own data) | Self | Consent (self) | Until project closure |
| Reviewer / collaborator contact info | Yes | Voluntary | Consent | Until project closure |
| User feedback (if collected) | Potentially | Voluntary | Consent | 2 years after collection |

### 2.2 Personal Data in MPC Observations

MPC's obs80 format includes **observer names** in the "Observer" field. This is:

- **Already fully public** — published on the MPC website and in MPC Circulars
- **Voluntarily contributed** — observers consent to publication as part of MPC submission process
- **Necessary for scientific attribution** — observational astronomy requires identifying who made the observation

Our processing does not:
- Combine observer names with non-public data
- Expose observer names in any new way
- Profile observers as individuals
- Make decisions about observers

Observer names appear in our `observations` table but are not features used in modeling.

---

## 3. Processing Purposes

| Purpose | Data Used | Lawful Basis |
|---------|-----------|--------------|
| Training NEO classifier | NEOCP candidates (anonymized at MPC level; observer names present but unused) | Legitimate interest — scientific research |
| Producing rankings | Real-time NEOCP data | Legitimate interest |
| Scientific publication | Aggregate results; no individual observer calling out | Legitimate interest |
| Software distribution | Author's own contact info | Consent |

---

## 4. Data Subjects' Rights (GDPR)

Since the only personal data we knowingly process is:

1. **Author's own data** — trivially satisfied (we control)
2. **Observer names in public MPC data** — derived from data already published; controller is MPC, not us

We do **not** act as a data controller for observer names. We are a downstream processor of public data. Individuals wishing to modify their observer name records should contact MPC directly.

If users voluntarily contact us (e.g., GitHub issues), we:

- Retain only what they provide
- Honor deletion requests (remove comments, close issues)
- Never use for purposes beyond the original interaction
- Do not share with third parties

---

## 5. Risks to Data Subjects

### 5.1 Risk Assessment

| Risk | Severity | Likelihood | Overall |
|------|----------|-----------|---------|
| Re-identification of observers | Low (names already public) | N/A | **Low** |
| Profiling of observers | We don't profile | Low | **Low** |
| Automated decision-making affecting observers | None | None | **None** |
| Cross-border data transfer exposure | Minimal (author is EU-based; data is public) | Low | **Low** |
| Breach exposing private data | Only author's own working data | Low | **Low** |

### 5.2 Mitigations

- Observer names are not indexed or searchable in our published outputs beyond what MPC publishes
- Aggregate statistics only in the paper
- No cross-linking of observer identities across sources
- Standard OS-level security on working machine (full-disk encryption, OS updates)

---

## 6. Data Transfers

| Source | Destination | Mechanism | Adequacy |
|--------|-------------|-----------|----------|
| MPC (US) | Author's workstation (EU) | HTTPS pull | GDPR Art. 49(1)(e) — public interest |
| JPL (US) | Author's workstation (EU) | HTTPS pull | Same |
| NASA (US) | Author's workstation (EU) | HTTPS pull | Same |
| Author (EU) | arXiv (US) | HTTPS publish | Public scientific discourse |
| Author (EU) | Zenodo (EU) | HTTPS publish | Intra-EU |
| Author (EU) | GitHub (US) | HTTPS push | Author consent |

All data processed is either:
- Already publicly available (doesn't trigger new transfer concerns)
- Author's own information (consent)

---

## 7. Retention

| Data | Retention | Justification |
|------|-----------|---------------|
| Raw MPC/JPL/NASA data | Indefinite | Scientific reproducibility; data is public |
| Derived datasets | Indefinite (public releases) | Scientific reproducibility |
| Training artifacts (checkpoints, logs) | Indefinite for released versions | Reproducibility |
| Pre-release working data | Until paper published + 2 years | Practical working horizon |
| Author's private correspondence (email, etc.) | Until project closure | Normal working records |

---

## 8. Data Security

See [THREAT_MODEL.md](./THREAT_MODEL.md) and [SECURITY_CONTROLS.md](./SECURITY_CONTROLS.md).

Key points for privacy:
- No access controls needed for public data
- Full-disk encryption on working machine protects any private data (e.g., pre-publication paper, author credentials)
- Secrets not committed to repos

---

## 9. Vendor / Third-Party Processors

| Processor | Role | DPA in Place | Location |
|-----------|------|--------------|----------|
| GitHub | Code hosting | GitHub's DPA (standard) | US |
| Overleaf | LaTeX authoring | Overleaf's DPA | UK/EU |
| Zenodo | Artifact archive | CERN-based | EU |
| Docker Hub / GHCR | Container registry | Standard DPAs | US |
| Cloud providers (GCP/AWS if used) | Occasional compute | Standard DPAs | US/EU |

All processors process public data only, or author's own data with consent.

---

## 10. DPO Contact

This is a single-researcher project; no DPO required under GDPR (threshold not met). Author acts as the data contact.

For privacy inquiries: see GitHub repo contact.

---

## 11. Review Cadence

- DPIA reviewed on significant scope changes
- Before any change in data sources
- Annually at minimum

---

## 12. Conclusion

This project processes:
1. Public astronomical data (no new privacy concerns)
2. Author's own data (trivially compliant)

**Overall privacy risk: LOW.** No high-risk processing identified. DPIA satisfies GDPR Art. 35 lightweight form.
