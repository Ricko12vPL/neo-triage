# System Architecture: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |
| **Version** | 1.0 |

This document describes the system architecture using the C4 model (Context → Container → Component → Code). For design rationale, see [TDD.md](../02-design/TDD.md).

---

## 1. C4 Level 1: System Context

Shows `neo-triage` in relation to external systems and users.

```mermaid
flowchart TB
    subgraph Users["Users"]
        U1[Follow-up observer]
        U2[Planetary defense researcher]
        U3[Peer reviewer]
    end
    
    subgraph NeoTriage["neo-triage"]
        NT[Bayesian Prioritization System]
    end
    
    subgraph External["External Systems"]
        MPC[Minor Planet Center]
        JPL[JPL CNEOS APIs]
        PDS[NASA PDS Archives]
        DONKI[NASA DONKI]
        NOAA[NOAA SWPC]
    end
    
    U1 -->|"requests target rankings"| NT
    U2 -->|"reproduces results"| NT
    U3 -->|"verifies methods"| NT
    
    NT -->|"pulls orbits, NEOCP, observations"| MPC
    NT -->|"pulls SBDB, CAD, Scout, Fireballs"| JPL
    NT -->|"pulls NEOWISE data"| PDS
    NT -->|"pulls space weather events"| DONKI
    NT -->|"pulls solar indices"| NOAA
    
    style NT fill:#1168bd,color:#fff
```

### 1.1 External System Contracts

| System | Protocol | Auth | SLA (observed) | Criticality |
|--------|----------|------|----------------|-------------|
| MPC (web archives) | HTTPS (bulk files) | None | Best-effort | BLOCKING |
| MPC (APIs) | HTTPS + JSON | None | Best-effort | BLOCKING |
| JPL SBDB | HTTPS + JSON | None | 99%+ observed | BLOCKING |
| JPL CAD | HTTPS + JSON | None | 99%+ observed | HIGH |
| NASA DONKI | HTTPS + JSON | API key | 99%+ observed | MEDIUM |
| NASA PDS | HTTPS (archived) | None | 99%+ observed | HIGH |
| NOAA SWPC | FTP / HTTPS | None | 99%+ observed | MEDIUM |

---

## 2. C4 Level 2: Container Diagram

Shows the major deployable/runnable units within `neo-triage`.

```mermaid
flowchart TB
    subgraph External["External Data Sources"]
        EXT[MPC / JPL / NASA / NOAA]
    end
    
    subgraph NeoTriage["neo-triage System"]
        INGEST["Ingestion Pipeline<br/>(Python, batch)"]
        STORE[("Parquet Lakehouse<br/>(local FS)")]
        FEATURE["Feature Engineering<br/>(Python + Polars)"]
        MODEL["Bayesian Classifier<br/>(Python + numpyro)"]
        OPT["Optimizer<br/>(Python + PuLP)"]
        SIM["Simulator<br/>(Python)"]
        CLI["CLI / API<br/>(Python + Typer)"]
        ARTIFACTS[("Paper & Figures<br/>(LaTeX + matplotlib)")]
    end
    
    subgraph Users["Users"]
        U[Researcher / Observer]
    end
    
    EXT -->|HTTPS| INGEST
    INGEST -->|writes| STORE
    STORE -->|reads| FEATURE
    FEATURE -->|features| MODEL
    FEATURE -->|features| OPT
    MODEL -->|posteriors| OPT
    MODEL -->|posteriors| SIM
    OPT -->|schedules| SIM
    SIM -->|metrics| ARTIFACTS
    MODEL -->|model card| ARTIFACTS
    
    U -->|commands| CLI
    CLI -->|orchestrates| INGEST
    CLI -->|orchestrates| MODEL
    CLI -->|orchestrates| OPT
    CLI -->|orchestrates| SIM
```

### 2.1 Container Responsibilities

| Container | Purpose | Runtime | State |
|-----------|---------|---------|-------|
| Ingestion | Pull + validate external data | Batch job | Stateless; writes to storage |
| Storage | Durable data store | Filesystem | Stateful (the lakehouse) |
| Feature Eng. | Cross-match + feature compute | Batch / on-demand | Stateless; reads/writes storage |
| Classifier | Bayesian inference | Batch (training), online (serving) | Stateful (model weights) |
| Optimizer | ILP solving | On-demand | Stateless |
| Simulator | Scenario execution | Batch | Stateless |
| CLI | Orchestration | Short-lived | Stateless |

### 2.2 Deployment Topology

v1 is **single-machine batch**. No distributed deployment.

- Single workstation or cloud VM
- 16+ cores, 32+ GB RAM recommended for training
- GPU optional but accelerates model training 10-50×
- All containers run as Python processes in the same environment
- Docker image for reproducibility (~4 GB)

---

## 3. C4 Level 3: Component Diagrams

### 3.1 Ingestion Pipeline Components

```mermaid
flowchart LR
    subgraph Ingestion["Ingestion Pipeline"]
        CONN[Connector<br/>base class]
        MPC_C[MPC Connectors]
        JPL_C[JPL Connectors]
        NASA_C[NASA Connectors]
        NOAA_C[NOAA Connectors]
        VAL[Validator]
        REG[Provenance<br/>Registry]
        WRITER[Parquet<br/>Writer]
    end
    
    CONN -.extends.-> MPC_C
    CONN -.extends.-> JPL_C
    CONN -.extends.-> NASA_C
    CONN -.extends.-> NOAA_C
    
    MPC_C --> VAL
    JPL_C --> VAL
    NASA_C --> VAL
    NOAA_C --> VAL
    VAL --> WRITER
    WRITER --> REG
```

### 3.2 Classifier Components

```mermaid
flowchart TB
    subgraph Classifier["Bayesian Classifier"]
        PRIOR[Prior Module<br/>NEOMOD3-based]
        LIK_T[Tracklet Likelihood]
        LIK_X[Cross-Survey Context<br/>Likelihood]
        LIK_E[Environmental Likelihood]
        INF[Inference Engine<br/>NUTS / VI]
        CAL[Calibration Layer]
        SERV[Serving API]
    end
    
    subgraph Inputs["Inputs"]
        F[Feature Store]
    end
    
    F --> LIK_T
    F --> LIK_X
    F --> LIK_E
    
    PRIOR --> INF
    LIK_T --> INF
    LIK_X --> INF
    LIK_E --> INF
    INF --> CAL
    CAL --> SERV
```

### 3.3 Optimizer Components

```mermaid
flowchart LR
    subgraph Optimizer["Optimizer"]
        VOI[Value-of-Information<br/>Calculator]
        OBS[Observability<br/>Computer]
        COST[Cost Model]
        SOLVER[ILP / Greedy<br/>Solver]
        SCHED[Schedule<br/>Generator]
    end
    
    P[Posteriors from<br/>Classifier] --> VOI
    N[Network Config] --> OBS
    N --> COST
    
    VOI --> SOLVER
    OBS --> SOLVER
    COST --> SOLVER
    SOLVER --> SCHED
```

---

## 4. Cross-Cutting Concerns

### 4.1 Observability

Every component emits structured logs and metrics. See [MONITORING.md](../08-operations/MONITORING.md).

**Log format:** JSON-structured, stderr-stream, processed by Python's `logging` + `structlog`.

**Metric taxonomy:**
- `ingestion.{source}.records` — counter
- `ingestion.{source}.duration_seconds` — histogram
- `ingestion.{source}.errors` — counter
- `classifier.predict.duration_seconds` — histogram
- `classifier.predict.posterior_entropy` — gauge
- `optimizer.solve.duration_seconds` — histogram
- `optimizer.solve.objective_value` — gauge
- `simulator.night.neos_confirmed` — counter

**Trace context:** `run_id` propagated through all pipeline stages; correlatable in logs.

### 4.2 Configuration

Configuration-as-code via Hydra (YAML + Python dataclass validation):

```
conf/
├── config.yaml                  # Top-level defaults
├── data/                        # Data source configs
│   ├── mpc.yaml
│   ├── jpl.yaml
│   └── ...
├── model/                       # Model hyperparameters
│   └── bayesian_v1.yaml
├── optimizer/                   # Network configs
│   ├── lco.yaml
│   ├── esa_neocc.yaml
│   └── global.yaml
└── scenario/                    # Simulation scenarios
    ├── historical_2024.yaml
    ├── lsst_year_1.yaml
    └── lsst_year_5.yaml
```

All configs under version control; changes via PR.

### 4.3 Secrets Management

Minimal: only the NASA API key.

- Stored in environment variable `NASA_API_KEY`
- Never committed to repo (`.gitignore` enforces; `pre-commit` hook scans)
- Loaded via `python-dotenv` in development
- Set via CI secrets in GitHub Actions

### 4.4 Error Handling Philosophy

- **Ingestion errors:** Retry transient; fail loudly on persistent; alert on schema violations
- **Data quality errors:** Quality flag on affected records; downstream filters respect flags
- **Model errors:** Refuse to serve if calibration drift > threshold
- **Optimizer errors:** Fall back from exact ILP to greedy; log degradation
- **Simulation errors:** Fail the run; don't partial-succeed

No silent degradation anywhere.

---

## 5. Data Flow Diagrams

### 5.1 Training Flow

```mermaid
flowchart LR
    A[MPC NEOCP<br/>Historical] --> B[Parse + Label]
    C[JPL SBDB] --> D[Enrich with<br/>orbital params]
    E[Survey metadata] --> F[Compute<br/>sky coverage]
    G[DONKI + NOAA] --> H[Daily env<br/>features]
    
    B --> X[Labeled<br/>training set]
    D --> X
    F --> X
    H --> X
    
    X --> Y[Train-val-test<br/>split]
    Y --> Z[MCMC training]
    Z --> M[Model checkpoint]
```

### 5.2 Serving Flow

```mermaid
flowchart LR
    A[NEOCP candidate<br/>tracklet] --> B[Compute features]
    C[Storage: sky coverage,<br/>env state] --> B
    B --> D[Classifier]
    D --> E[Posterior<br/>P(NEO)]
    E --> F[Optimizer]
    G[Network config] --> F
    F --> H[Ranked<br/>target list]
```

### 5.3 Paper Reproduction Flow

```mermaid
flowchart TB
    A["make reproduce-paper"] --> B[Ingest all data<br/>at pinned versions]
    B --> C[Run training<br/>with fixed seed]
    C --> D[Run validation]
    D --> E[Run scenarios]
    E --> F[Generate figures]
    F --> G[Compile LaTeX]
    G --> H[paper.pdf]
    
    style A fill:#90ee90
    style H fill:#90ee90
```

---

## 6. Scalability Analysis

### 6.1 Current Scale (v1)

| Dimension | Volume | Constraint |
|-----------|--------|-----------|
| Historical NEOCP candidates | ~50K records | Fits in RAM |
| NEO catalog | ~40K objects | Fits in RAM |
| MBA catalog | ~1.4M objects | Fits in RAM |
| MPC observations | 300M+ records | Polars streaming |
| Sky coverage (HEALPix) | ~3K pixels × ~3K nights | ~100 MB |
| Per-night candidates | 27 (today) → 130 (LSST) | Fits in RAM |
| Follow-up network | 50-100 telescopes | Trivially scales |

### 6.2 Bottlenecks

1. **Observation database parsing** — 300M records; single-pass with Polars streaming
2. **MCMC training** — minutes to hours depending on hierarchy depth
3. **ILP solving for large networks** — potential bottleneck; greedy fallback

### 6.3 Future Scale (v2+)

Not in v1 scope but worth considering:
- Real-time per-candidate inference: requires serving infrastructure
- Multiple users simultaneously: requires state management
- Cross-observatory coordination: requires integration protocols

---

## 7. Security Boundary

Full analysis: [07-security/THREAT_MODEL.md](../07-security/THREAT_MODEL.md).

Summary:
- **Trust boundary 1:** External HTTPS → ingestion layer (untrusted input; validate all)
- **Trust boundary 2:** User input → CLI (low risk; no multi-tenant concerns)
- **Data sensitivity:** All data is public scientific data; no PII, no classified content

---

## 8. Disaster Recovery

**RPO (Recovery Point Objective):** 24 hours (daily git commits)

**RTO (Recovery Time Objective):** 48 hours (re-run ingestion from scratch)

**Backup strategy:**
- Code: Git (GitHub, with mirror)
- Data: Raw data reingestable from sources; derived data regeneratable
- Model checkpoints: versioned releases on Zenodo/GitHub Releases
- Paper + figures: Git-tracked

**No data is irrecoverable.** Worst case: re-ingest from sources (~24h), retrain (~4h).
