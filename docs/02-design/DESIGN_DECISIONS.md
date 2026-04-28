# Design Decisions: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |

Architecture Decision Records (ADRs) for key choices. Full rationale in [TDD.md](./TDD.md); this document is a concise reference.

---

## ADR Template

Each decision follows a standard structure:

- **Context:** What prompted this decision?
- **Decision:** What did we choose?
- **Consequences:** What are the implications?
- **Alternatives:** What did we reject, and why?

---

## ADR-001: Hierarchical Bayesian Model over Deep Learning

**Date:** 2026-04-17  
**Status:** ACCEPTED

**Context:** We need a classifier that produces calibrated uncertainty for NEOCP candidates with limited training data (~24K labeled tracklets).

**Decision:** Use a 4-level hierarchical Bayesian model (numpyro backend), not a deep learning model or a pure boosted-tree ensemble.

**Consequences:**
- ✅ Calibrated probabilities by construction
- ✅ Principled incorporation of population priors (NEOMOD3)
- ✅ Hierarchical structure handles small-class data (comets, artifacts)
- ✅ Amenable to our cross-survey context features
- ❌ Slower training than trees
- ❌ More engineering complexity than XGBoost
- ❌ Requires statistical literacy from reviewers

**Alternatives rejected:**
- **Deep Transformer:** Too hungry for data; opaque; calibration requires extra machinery
- **XGBoost/LightGBM:** Strong baseline but point estimates; cross-survey context awkward
- **Gaussian Processes:** Doesn't scale; O(n³) complexity

**Reference:** [TDD §5.4](./TDD.md#54-bayesian-classifier), [MODEL_CARD.md](../05-ml/MODEL_CARD.md)

---

## ADR-002: Parquet Lakehouse over Relational Database

**Date:** 2026-04-17  
**Status:** ACCEPTED

**Context:** We need durable storage for raw + derived datasets totaling ~35 GB.

**Decision:** Parquet files on local filesystem, organized by source + version.

**Consequences:**
- ✅ Excellent for analytical queries (columnar)
- ✅ Zero infrastructure burden
- ✅ Easy reproducibility (data as files)
- ✅ Immutability by convention enforces provenance
- ❌ No transactions
- ❌ Writer serialization required (single-writer assumption)
- ❌ No built-in time-travel (we roll our own via versioning)

**Alternatives rejected:**
- **PostgreSQL:** Row-oriented; slower for our analytical workloads
- **DuckDB:** Good option but unnecessary added dependency for v1
- **Cloud storage (S3):** Costs money; we don't need distributed access
- **Iceberg/Delta:** Complexity justified only for multi-writer production workloads

**Reference:** [TDD §5.2](./TDD.md#52-storage-layer)

---

## ADR-003: Python 3.12+ with Polars Primary, Pandas Compat

**Date:** 2026-04-17  
**Status:** ACCEPTED

**Context:** Language and DataFrame library choice.

**Decision:** Python 3.12+ with Polars as the primary DataFrame library; provide pandas compatibility in public API return types.

**Consequences:**
- ✅ Polars handles our largest tables (MPC observations, 300M+ rows) natively
- ✅ Excellent performance without complex sharding
- ✅ Python ecosystem for astronomy (astropy, astroquery, numpyro)
- ✅ Author expertise
- ❌ Polars is younger; API churn risk (mitigated by version pinning)
- ❌ Users expecting pandas need to adapt

**Alternatives rejected:**
- **Pandas alone:** Doesn't handle our largest tables efficiently
- **R:** Astronomy ecosystem weaker; no path to ML framework of choice
- **Julia:** Fast but smaller astronomy library base; higher onboarding cost
- **Dask:** Not needed for our scale; Polars handles it simpler

**Reference:** [TDD §6.1](./TDD.md#61-core-stack)

---

## ADR-004: ILP (Exact) + Greedy (Fallback) for Optimization

**Date:** 2026-04-17  
**Status:** ACCEPTED

**Context:** The follow-up allocation problem has combinatorial structure; we need both provable quality (for the paper) and scalability (for LSST).

**Decision:** Formulate as Integer Linear Program; solve exactly with PuLP+CBC for small instances; fall back to a bounded greedy heuristic for large.

**Consequences:**
- ✅ Exact solutions when possible (paper-strong)
- ✅ Scalable approximation when needed
- ✅ Open-source toolchain (no Gurobi license)
- ✅ Both solvers share the same problem formulation
- ❌ Two code paths to maintain
- ❌ Greedy quality bounds require proof (in paper)

**Alternatives rejected:**
- **Reinforcement learning:** Sample inefficient; harder to verify; scope creep
- **Commercial solvers (Gurobi):** License issues for open-source distribution
- **Pure greedy:** Too weak for paper's headline claims
- **Exact MIP with warm-start:** Over-engineering for our scale

**Reference:** [TDD §5.5](./TDD.md#55-optimizer)

---

## ADR-005: No Pickle in Persisted Artifacts

**Date:** 2026-04-17  
**Status:** ACCEPTED

**Context:** Python's pickle format is widely used but has well-known RCE risks and unstable cross-version behavior.

**Decision:** Never persist artifacts (models, data, caches) via pickle. Use safetensors for weights, Parquet for data, JSON for configs.

**Consequences:**
- ✅ No RCE risk for downstream users loading our models
- ✅ Versioned, documented formats
- ✅ Safer long-term reproducibility
- ❌ Some numpy/scikit objects require custom serialization
- ❌ Extra conversion code

**Alternatives rejected:**
- **Pickle:** Security issue; fragility across versions
- **joblib (pickle under hood):** Same security profile
- **ONNX:** Overkill; mainly for cross-framework portability

**Reference:** [THREAT_MODEL.md §5.6 EoP-1](../07-security/THREAT_MODEL.md#56-elevation-of-privilege), [SECURITY_CONTROLS AI-3](../07-security/SECURITY_CONTROLS.md)

---

## ADR-006: Batch/Offline for v1; Real-time is v2

**Date:** 2026-04-17  
**Status:** ACCEPTED

**Context:** Real-time NEOCP ingestion + serving would add substantial complexity.

**Decision:** v1 is batch/offline: historical data + periodic refresh. Real-time integration is explicitly v2 scope.

**Consequences:**
- ✅ Focus on scientific contribution, not infra
- ✅ Reproducibility simpler
- ✅ Deployment model clearer (not a service)
- ❌ Can't deliver tonight's rankings to production operators
- ❌ Validation is simulation-based, not live

**Alternatives rejected:**
- **Stream-processing (Kafka/Flink) from day one:** Premature
- **Polling every N minutes:** Between batch and stream; awkward

**Reference:** [PRD §1.5](../01-product/PRD.md#15-out-of-scope-for-v1-may-revisit-in-v2), [TDD §8.1](./TDD.md#81-batch-vs-real-time)

---

## ADR-007: MIT License

**Date:** 2026-04-17  
**Status:** ACCEPTED

**Context:** We need a license for code distribution.

**Decision:** MIT License for code; CC-BY-4.0 for data/documentation.

**Consequences:**
- ✅ Maximum adoption in academic community
- ✅ Permissive; no copyleft surprises
- ✅ Compatible with most downstream uses including commercial
- ❌ No patent-retaliation clause (vs Apache 2.0)
- ❌ No share-alike (vs GPL/MPL)

**Alternatives rejected:**
- **Apache 2.0:** Slightly heavier; small audience perceives as corporate
- **GPL:** Copyleft creates friction for scientific adoption
- **BSD-3:** Near-identical to MIT; MIT is more common
- **Proprietary:** Against open-science goal

---

## ADR-008: numpyro over PyMC

**Date:** 2026-04-17  
**Status:** ACCEPTED

**Context:** Choice of probabilistic programming framework.

**Decision:** numpyro (JAX backend).

**Consequences:**
- ✅ Fast NUTS; GPU acceleration via JAX
- ✅ Cleaner integration with JAX-native tooling
- ✅ Modern API
- ❌ Smaller ecosystem than PyMC
- ❌ Slightly harder debugging due to JAX traces

**Alternatives rejected:**
- **PyMC:** Mature but slower NUTS; Theano/Aesara/PyTensor churn historically
- **Stan:** Excellent but Python bindings less ergonomic
- **TensorFlow Probability:** TF ecosystem less aligned with our needs
- **Hand-rolled MCMC:** Reinvention

---

## ADR-009: Semantic Versioning + Decoupled Model Versions

**Date:** 2026-04-17  
**Status:** ACCEPTED

**Context:** Code and models evolve at different rates; we need clear versioning.

**Decision:** SemVer 2.0 for code (`vX.Y.Z`). Separate semver for models (`model-vX.Y.Z`). Compatibility matrix documents which code supports which model.

**Consequences:**
- ✅ Independent release cadences
- ✅ Users can upgrade code without forced model retraining
- ✅ Clear compatibility story
- ❌ Extra matrix to maintain

**Reference:** [RELEASE_PROCESS.md §1](../11-governance/RELEASE_PROCESS.md#1-versioning-policy)

---

## ADR-010: Paper Journal Target — PSJ (then A&A)

**Date:** 2026-04-17  
**Status:** ACCEPTED

**Context:** Choice of primary journal submission target.

**Decision:** Planetary Science Journal (PSJ) first; A&A as fallback; arXiv simultaneous.

**Consequences:**
- ✅ PSJ is open-access (aligns with open-science goals)
- ✅ Planetary focus matches audience
- ✅ Reasonable review timeline
- ❌ Newer journal; lower perceived prestige than Icarus
- ❌ If rejected, reformat effort for A&A

**Reference:** [TDD §7.4](./TDD.md#74-paper-target-journal)

---

## Adding New ADRs

When making a significant design decision:

1. Copy the template at the top
2. Assign next ADR number (ADR-011, ADR-012, ...)
3. Fill context / decision / consequences / alternatives
4. Link to relevant PRs / RFCs
5. Update this index if decision supersedes a prior ADR

---

## Superseded Decisions

None yet.

---

## Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-04-17 | Initial 10 ADRs |
