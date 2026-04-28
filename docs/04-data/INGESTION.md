# Data Ingestion: neo-triage

| | |
|---|---|
| **Author** | Kacper Saks |
| **Status** | DRAFT |
| **Last Updated** | 2026-04-17 |

Specification of how external data is pulled, validated, and stored.

---

## 1. Source Inventory

### 1.1 Source Catalog

| ID | Source | Type | Access | Auth | Update |
|----|--------|------|--------|------|--------|
| S-01 | MPC MPCORB | Bulk file | HTTPS `https://minorplanetcenter.net/Extended_Files/mpcorb_extended.json.gz` | None | Monthly |
| S-02 | MPC NEO lists | Bulk files | HTTPS `https://minorplanetcenter.net/iau/lists/` | None | Daily |
| S-03 | MPC observations (obs80) | Bulk file | HTTPS `https://minorplanetcenter.net/iau/ECS/MPCAT-OBS/` | None | Monthly |
| S-04 | Vereš et al. 2025 supplementary | Bulk file | Zenodo / journal supplement | None | Once |
| S-05 | JPL SBDB Query API | REST | `https://ssd-api.jpl.nasa.gov/sbdb_query.api` | None | On-demand |
| S-06 | JPL SBDB Lookup API | REST | `https://ssd-api.jpl.nasa.gov/sbdb.api` | None | On-demand |
| S-07 | JPL CAD API | REST | `https://ssd-api.jpl.nasa.gov/cad.api` | None | On-demand |
| S-08 | JPL Scout API | REST | `https://ssd-api.jpl.nasa.gov/scout.api` | None | Real-time |
| S-09 | JPL Sentry | REST | `https://ssd-api.jpl.nasa.gov/sentry.api` | None | Real-time |
| S-10 | JPL Fireball API | REST | `https://ssd-api.jpl.nasa.gov/fireball.api` | None | On-demand |
| S-11 | NEOWISE PDS | Archive | `https://sbn.psi.edu/pds/resource/neowisediam.html` | None | Static |
| S-12 | NASA DONKI | REST | `https://api.nasa.gov/DONKI/{event}` | API key | On-demand |
| S-13 | NOAA SWPC indices | FTP / HTTPS | `https://services.swpc.noaa.gov/` | None | Daily |
| S-14 | MPC Pointings | Not fully public | TBD | TBD | TBD |
| S-15 | MPC Observatory codes | HTTPS | `https://www.minorplanetcenter.net/iau/lists/ObsCodes.html` | None | Rarely |

### 1.2 Source Risk Classification

- **BLOCKING:** S-01, S-02, S-04, S-05, S-06, S-07
- **HIGH:** S-08, S-09, S-10, S-11, S-15
- **MEDIUM:** S-12, S-13
- **OPTIONAL:** S-14 (fallback available)

---

## 2. Connector Specifications

### 2.1 Base Connector Contract

All connectors implement:

```python
class Connector(ABC):
    source_id: str                   # e.g. "S-01"
    source_name: str                 # Human-readable
    source_url: str                  # Canonical URL
    output_table: str                # Target table name
    update_frequency: Frequency      # ONCE, DAILY, MONTHLY, ON_DEMAND
    
    @abstractmethod
    def fetch(self, since: datetime | None) -> bytes: ...
    
    @abstractmethod
    def parse(self, raw: bytes) -> pl.DataFrame: ...
    
    @abstractmethod
    def validate(self, df: pl.DataFrame) -> ValidationReport: ...
    
    def ingest(self, since: datetime | None = None) -> IngestionResult: ...
```

### 2.2 Per-Source Details

#### S-01: MPC MPCORB

- **Fetch:** HTTP GET on bulk gzipped JSON (~50 MB compressed)
- **Parse:** Line-delimited JSON via Polars
- **Transform:** Extract orbital elements, compute MOID, assign orbit class
- **Target table:** `mba_catalog` (for all) + filter to `neo_catalog` for NEOs
- **Rate limit:** Not applicable (single file)
- **Caching:** Use HTTP `If-Modified-Since` header
- **Error modes:** 
  - 5xx / timeout → retry with exponential backoff (max 5)
  - Malformed JSON → fail; alert
  - Record count < 1M → suspicious; fail with warning

#### S-03: MPC Observations (obs80)

- **Fetch:** HTTP GET on bulk files, chunked
- **Parse:** Fixed-width format parser (column positions per MPC spec)
- **Size:** ~30 GB uncompressed
- **Strategy:** Stream parse; write to partitioned Parquet (by year)
- **Expected runtime:** ~4-6 hours on commodity hardware
- **Error modes:**
  - Partial download → resume with HTTP Range
  - Parse failures on specific lines → log + skip (< 0.01% expected)
  - Per-year file parses in isolation; failures don't block other years

#### S-05: JPL SBDB Query API

- **Endpoint:** `GET https://ssd-api.jpl.nasa.gov/sbdb_query.api?fields=...&sb-kind=a&sb-group=neo&limit=...`
- **Batch size:** 50,000 records per request (API limit)
- **Parse:** JSON → Polars DataFrame
- **Fields requested:** ~40 fields covering all of `neo_catalog`
- **Pagination:** via `limit-from` parameter
- **Rate limit:** Not publicly stated; throttle to 1 req/sec to be safe
- **Error modes:**
  - 429 → exponential backoff
  - Partial records → fail whole batch; retry

#### S-07: JPL CAD API

- **Endpoint:** `GET https://ssd-api.jpl.nasa.gov/cad.api?neo=true&date-min=...&date-max=...&dist-max=0.1`
- **Strategy:** Iterate by date chunks (1-year per request to stay under response size limits)
- **Response:** JSON with array of records

#### S-08: JPL Scout API

- **Endpoint:** `GET https://ssd-api.jpl.nasa.gov/scout.api`
- **Content:** Current NEOCP candidates with hazard assessments
- **Ingestion mode:** Snapshot every N minutes (for simulation realism)
- **Historical:** Scout does not archive; we must snapshot live or use Wayback Machine
- **Note:** For v1, we primarily use this prospectively; historical reconstruction is limited

#### S-10: JPL Fireball API

- **Endpoint:** `GET https://ssd-api.jpl.nasa.gov/fireball.api`
- **Strategy:** Single request (small dataset, ~1K records)
- **Parse:** JSON
- **Additional:** Download lightcurve CSVs for events that have them

#### S-11: NEOWISE PDS

- **Access:** Download PDS4 bundle
- **Parse:** PDS4 XML labels + tabular data
- **Library:** `pds4_tools` Python package
- **Transform:** Normalize units (km, albedo as dimensionless)
- **Target table:** `neowise_physical`

#### S-12: NASA DONKI

- **Endpoint family:** `https://api.nasa.gov/DONKI/{CME|FLR|GST|IPS|SEP|MPC|RBE|HSS}`
- **Auth:** Query parameter `api_key=$NASA_API_KEY`
- **Rate limit:** 1000/hr with key
- **Strategy:** Per event type, paginate by date range (yearly chunks)
- **Normalize:** Unified `space_weather` table

#### S-13: NOAA SWPC

- **Access:** HTTP download of daily solar indices
- **Files needed:**
  - `daily_solar_indices.txt` (F10.7, Kp)
  - `sunspot_number.txt`
- **Parse:** Fixed-format text
- **Time range:** 1950-present (more than we need)

---

## 3. Ingestion Orchestration

### 3.1 DAG

```mermaid
flowchart TB
    START([Start Ingestion]) --> AUTH[Verify API keys]
    AUTH --> PARALLEL[Run independent sources in parallel]
    
    subgraph Parallel["Parallel Execution"]
        P1[S-01: MPCORB]
        P2[S-05: SBDB]
        P3[S-10: Fireballs]
        P4[S-11: NEOWISE]
        P5[S-12: DONKI]
        P6[S-13: NOAA]
        P7[S-15: Observatories]
    end
    
    PARALLEL --> P1
    PARALLEL --> P2
    PARALLEL --> P3
    PARALLEL --> P4
    PARALLEL --> P5
    PARALLEL --> P6
    PARALLEL --> P7
    
    P2 --> DEPS[Wait for SBDB]
    DEPS --> P8[S-07: CAD]
    DEPS --> P9[S-09: Sentry]
    
    P1 --> SERIAL[Serial / heavy]
    P3 --> SERIAL
    P4 --> SERIAL
    P5 --> SERIAL
    P6 --> SERIAL
    P7 --> SERIAL
    P8 --> SERIAL
    P9 --> SERIAL
    
    SERIAL --> P10[S-03: Observations<br/>4-6 hours]
    SERIAL --> P11[S-02: NEO lists]
    
    P10 --> XMATCH[Cross-match<br/>& derive]
    P11 --> XMATCH
    
    XMATCH --> COVERAGE[Compute sky<br/>coverage HEALPix]
    COVERAGE --> END([End])
```

### 3.2 CLI Commands

```bash
# Full refresh (~8 hours)
neo-triage ingest all

# Specific source
neo-triage ingest S-05

# Incremental (since last run)
neo-triage ingest all --since=2026-04-01

# Validate only (no writes)
neo-triage ingest all --dry-run
```

### 3.3 Scheduling (Future)

For a potential v2 operational deployment:

| Source | Frequency | Tool |
|--------|-----------|------|
| S-02, S-08, S-09, S-12, S-13 | Daily | cron or Airflow DAG |
| S-01, S-05, S-07 | Weekly | cron |
| S-03 | Monthly | cron |
| S-04, S-11, S-15 | Once / rare | Manual |

v1 is manual/on-demand only.

---

## 4. Provenance Tracking

Every ingestion writes a manifest:

```json
{
  "source_id": "S-05",
  "source_url": "https://ssd-api.jpl.nasa.gov/sbdb_query.api?...",
  "retrieved_at": "2026-04-17T14:32:15Z",
  "git_commit": "a3f1b2c4d5e6...",
  "code_version": "0.1.0",
  "raw_bytes_sha256": "abc123...",
  "parsed_record_count": 39847,
  "validation_status": "PASSED",
  "validation_report": {...},
  "output_path": "data/raw/jpl_sbdb_neos/v=2026-04-17/neos.parquet",
  "ingestion_duration_seconds": 42.3,
  "errors": []
}
```

Stored alongside data: `data/raw/{source}/v={version}/_manifest.json`.

---

## 5. Validation Framework

### 5.1 Schema Validation

Every table has a Polars/Pydantic schema. Validation runs on every write:

```python
class NeoCatalogSchema(pl.DataFrame):
    spkid: pl.Int64
    designation: pl.Utf8
    orbit_class: pl.Categorical  # AMOR, APOLLO, ATEN, IEO, ATIRA
    pha_flag: pl.Boolean
    semi_major_axis_au: pl.Float64  # > 0
    eccentricity: pl.Float64  # [0, 1)
    inclination_deg: pl.Float64  # [0, 180]
    H_magnitude: pl.Float32
    ...
    
    @classmethod
    def validate(cls, df: pl.DataFrame) -> ValidationReport:
        issues = []
        if not (df["semi_major_axis_au"] > 0).all():
            issues.append("semi_major_axis_au must be positive")
        # ... other checks
        return ValidationReport(passed=not issues, issues=issues)
```

### 5.2 Semantic Validation

Beyond schema:

- Cross-reference: all `spkid` in `neo_catalog` resolvable via SBDB Lookup on spot-check
- Completeness: record count within expected range (based on historical baseline)
- Referential integrity: `close_approaches.spkid` exists in `neo_catalog`
- Temporal: `observation_datetime` not in future

### 5.3 Quality Metrics

Logged per ingestion:

- Record count (vs previous runs)
- Null rates per column
- Duplicate key count
- Schema violation count

Alerts triggered if metrics drift > 3σ from baseline.

---

## 6. Performance Targets

| Source | Target Duration | Expected Actual |
|--------|----------------|-----------------|
| S-01 MPCORB | ≤ 5 min | ~3 min |
| S-03 Observations | ≤ 6 hours | ~4 hours |
| S-05 SBDB NEOs | ≤ 10 min | ~5 min |
| S-07 CAD | ≤ 20 min | ~10 min |
| S-11 NEOWISE | ≤ 5 min | ~2 min |
| S-12 DONKI (all types, 16 yrs) | ≤ 30 min | ~20 min |
| S-13 NOAA | ≤ 5 min | ~1 min |
| **Full refresh** | **≤ 8 hours** | **~6 hours** |

---

## 7. Rate Limits & Throttling

| Source | Observed Limit | Our Strategy |
|--------|---------------|--------------|
| MPC web | None published | 1 req/sec max; bulk files for heavy data |
| JPL SBDB | None published | 1 req/sec; retry on 429/503 |
| NASA API | 1000/hr (keyed) | ~200/hr peak; well within |
| NOAA | None published | 1 req/sec |

All clients implement:
- Exponential backoff (base 1s, max 60s, 5 retries)
- Connection pooling via `requests.Session`
- `User-Agent: neo-triage/0.1 (research; contact: ...)` for identification

---

## 8. Testing

Every connector has:

- **Unit tests** with fixtures (mocked HTTP)
- **Integration tests** hitting live APIs (tagged `@pytest.mark.integration`; run only in CI nightly)
- **Contract tests** validating response schema hasn't changed

Fixtures stored in `tests/fixtures/ingestion/{source}/`.

---

## 9. Failure Modes

| Failure | Detection | Recovery |
|---------|-----------|----------|
| Source down (5xx) | HTTP status | Retry with backoff; alert if > 10 min |
| Schema change | Validation fails | Fail the ingestion; manual investigation |
| Data regression (record count drop) | Quality metric check | Alert; keep previous version |
| Disk full | Write fails | Abort; alert |
| Auth failure | HTTP 401/403 | Fail; check API key |
| Parse failure | Parser exception | Log context; quarantine record or fail |

Full incident procedures: [INCIDENT_RESPONSE.md](../08-operations/INCIDENT_RESPONSE.md).
