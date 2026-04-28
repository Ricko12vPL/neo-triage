# Data Lineage: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |

Data provenance tracking — where each record came from, how it was transformed, and what depends on it.

---

## 1. Why Lineage Matters

Scientific reproducibility requires knowing:

1. **Which data was used** to produce a given result
2. **Which code** transformed it
3. **When** the transformation happened
4. **Who** (or what system) triggered it

Without lineage, paper results cannot be re-validated after the fact. With lineage, any result can be traced end-to-end.

---

## 2. Lineage Model

### 2.1 Conceptual

```mermaid
flowchart LR
    S[Source URL] -->|retrieved at T| R[Raw file]
    R -->|parsed by code@commit| D1[Derived dataset v1]
    D1 -->|processed by code@commit| D2[Derived dataset v2]
    D2 -->|consumed by| M[Model training]
    D2 -->|consumed by| F[Paper figure]
    
    style S fill:#ffcccc
    style R fill:#ffe6cc
    style D1 fill:#ccffcc
    style D2 fill:#ccffcc
    style M fill:#ccccff
    style F fill:#ccccff
```

Every edge in this graph is recorded with metadata.

### 2.2 Metadata Captured Per Step

| Field | Example |
|-------|---------|
| `source_url` | `https://ssd-api.jpl.nasa.gov/sbdb_query.api?...` |
| `retrieved_at` | `2026-04-17T14:32:15Z` |
| `raw_sha256` | `abc123...` |
| `parsed_count` | `39847` |
| `git_commit` | `a3f1b2c4d5e6...` |
| `code_version` | `0.1.0` |
| `parent_datasets` | `["data/raw/jpl_sbdb_neos/v=2026-04-15/neos.parquet"]` |
| `ingestion_duration_s` | `42.3` |
| `validation_status` | `PASSED` |

Stored in sidecar manifests: `data/<tier>/<source>/v=<version>/_manifest.json`.

---

## 3. Lineage Hierarchy

### 3.1 Level 0: External Sources

| Source | Canonical URL |
|--------|---------------|
| S-01 MPC MPCORB | `https://minorplanetcenter.net/Extended_Files/mpcorb_extended.json.gz` |
| S-05 JPL SBDB | `https://ssd-api.jpl.nasa.gov/sbdb_query.api` |
| S-07 JPL CAD | `https://ssd-api.jpl.nasa.gov/cad.api` |
| ... | (full list: [INGESTION.md §1.1](./INGESTION.md#11-source-catalog)) |

Level 0 lineage captures: exactly which URL at exactly which time returned exactly which bytes.

### 3.2 Level 1: Raw Ingested

Parquet files in `data/raw/<source>/v=<date>/`. Lineage record points to Level 0 URL + retrieval metadata.

### 3.3 Level 2: Derived / Cross-matched

Parquet in `data/processed/`. Lineage record lists parent Level 1 datasets + transformation code commit.

Examples:
- `neocp_candidates_labeled` — joins NEOCP with MPC designations
- `sky_coverage` — derived from pointings + survey metadata
- `candidates_with_context` — features F-X joined to candidates

### 3.4 Level 3: Features

Per-candidate feature vectors in `data/features/v=<version>/`. Lineage points to all Level 2 inputs.

### 3.5 Level 4: Model Artifacts

Checkpoints in `models/model-v<version>/`. Lineage points to training data version + training code commit + hyperparameters.

### 3.6 Level 5: Paper Outputs

Figures and tables in `paper/figures/` and `paper/tables/`. Lineage points to model checkpoint + plotting code commit.

---

## 4. Lineage Queries

### 4.1 Upstream: "What produced this figure?"

Given `paper/figures/figure3.pdf`:

```bash
neo-triage lineage --upstream paper/figures/figure3.pdf
```

Output:
```
paper/figures/figure3.pdf
├─ produced by: src/plotting/figure3.py @ commit a3f1b2c
├─ input: models/model-v1.0/checkpoint.safetensors
│  ├─ trained from: data/features/v=2026-04-16/features.parquet
│  │  ├─ derived from: data/processed/neocp_labeled/v=2026-04-16/neocp.parquet
│  │  │  ├─ derived from: data/raw/veres_2025/neocp_history.parquet
│  │  │  │  └─ source: Zenodo DOI 10.5281/zenodo.xxxxx, retrieved 2026-04-10
│  │  │  └─ ...
│  │  └─ ...
│  └─ config: conf/model/bayesian_v1.yaml @ commit a3f1b2c
└─ code: neo-triage v0.3.0
```

### 4.2 Downstream: "What depends on this source?"

Given that MPC MPCORB format changed:

```bash
neo-triage lineage --downstream data/raw/mpc_mpcorb
```

Output lists all derived datasets, models, and figures affected.

### 4.3 Reproducibility: "Reproduce this exact output"

```bash
neo-triage lineage --reproduce paper/figures/figure3.pdf --output repro/
```

Regenerates figure from recorded inputs + code commit.

---

## 5. Implementation

### 5.1 Manifest Format

Each `_manifest.json`:

```json
{
  "dataset_id": "neocp_labeled",
  "version": "v=2026-04-16",
  "level": 2,
  "created_at": "2026-04-16T10:23:41Z",
  "produced_by": {
    "code": "src/processing/label_neocp.py",
    "git_commit": "a3f1b2c4d5e6...",
    "code_version": "0.3.0"
  },
  "inputs": [
    {
      "dataset_id": "mpc_neocp_history",
      "version": "v=2026-04-15",
      "sha256": "def456..."
    },
    {
      "dataset_id": "mpc_mpcorb",
      "version": "v=2026-04-15",
      "sha256": "789abc..."
    }
  ],
  "outputs": [
    {
      "path": "data/processed/neocp_labeled/v=2026-04-16/neocp.parquet",
      "sha256": "012def...",
      "record_count": 24398
    }
  ],
  "config": {
    "match_tolerance_arcsec": 5,
    "match_tolerance_seconds": 60
  },
  "runtime_seconds": 127.5,
  "validation": {
    "schema": "PASSED",
    "semantic": "PASSED"
  }
}
```

### 5.2 Lineage Graph Storage

Manifests aggregated into a local graph (NetworkX) on `neo-triage lineage` invocation. For v1, no persistent graph DB; graph built on-demand from manifests.

### 5.3 Git-based Code Lineage

Every manifest records `git_commit`. Together with pinned dependencies (`requirements.txt` with hashes), this allows exact code-level reproduction.

---

## 6. Lineage for Published Artifacts

Artifacts published externally (paper, Zenodo dataset, OSS model) include lineage pointers:

- **Paper** — explicit "Data Availability" section listing sources + versions
- **Zenodo dataset** — accompanying `lineage.json` with full manifest chain
- **Model release** — `MODEL_CARD.md` §2 references training data version + code version

---

## 7. What Lineage Does NOT Track

Explicit non-goals:

- **Human decision lineage.** We don't track who decided what (PRs + RFC system serve this).
- **Real-time lineage updates.** Manifests written at write-time only.
- **Cross-machine lineage.** Single-machine v1; cross-machine is v2 if adopted operationally.
- **Column-level lineage.** Table-level is sufficient for our scale.

---

## 8. Retention

Lineage manifests retained indefinitely. Even if a dataset version is garbage-collected, its manifest remains so that old results remain traceable (though not reproducible from local artifacts alone; would require re-ingesting from source).

---

## 9. Lineage & Security

Lineage records do not contain secrets. API keys stripped from recorded URLs.

Example:
- Source: `https://api.nasa.gov/DONKI/CME?api_key=XXX&startDate=...`
- Recorded: `https://api.nasa.gov/DONKI/CME?api_key=<REDACTED>&startDate=...`

---

## 10. Change Log

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-04-17 | Initial lineage model |
