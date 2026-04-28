"""JPL Small-Body Database (SBDB) connector.

Pulls orbital and physical parameters for known Near-Earth Objects from
NASA JPL's Small-Body Database via the public sbdb_query API.

Source: https://ssd-api.jpl.nasa.gov/doc/sbdb_query.html
License: NASA public domain.
Rate limit: 50k objects per query (per JPL docs).

References:
    - docs/04-data/INGESTION.md §JPL SBDB
    - docs/04-data/DATA_MODEL.md §neo_catalog table
    - https://ssd-api.jpl.nasa.gov/doc/sbdb_query.html
"""

from __future__ import annotations

import json
import logging
from datetime import datetime
from typing import Any

import httpx
import polars as pl
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from neo_triage.ingestion.base import (
    Connector,
    Frequency,
    ValidationReport,
)

logger = logging.getLogger(__name__)

# JPL SBDB query API endpoint
SBDB_QUERY_URL = "https://ssd-api.jpl.nasa.gov/sbdb_query.api"

# Fields requested from SBDB. Mapping:
#   spkid: SPK-ID (unique per object)
#   full_name: e.g. "(99942) Apophis"
#   neo: Y/N flag (we filter neo=Y in the query but also return for verification)
#   pha: Y/N PHA flag
#   class: orbit class (ATEN, APOLLO, AMOR, ATIRA)
#   H: absolute magnitude
#   diameter: estimated diameter (km, may be null)
#   albedo: geometric albedo (may be null)
#   a: semi-major axis (au)
#   e: eccentricity
#   i: inclination (deg)
#   om: longitude of ascending node (deg)
#   w: argument of perihelion (deg)
#   ma: mean anomaly (deg)
#   moid: minimum orbit intersection distance with Earth (au)
#   epoch: orbit epoch (JD)
#   producer: orbit solution producer
#   first_obs: first observation date (UTC)
#   last_obs: last observation date (UTC)
SBDB_FIELDS = (
    "spkid,full_name,neo,pha,class,H,diameter,albedo,"
    "a,e,i,om,w,ma,moid,epoch,producer,first_obs,last_obs"
)


class JplSbdbConnector(Connector):
    """Bulk JPL SBDB query for all known Near-Earth Objects.

    Fetches the current snapshot of NEO orbital + physical parameters.
    Result is stored as Parquet matching the ``neo_catalog`` schema in
    docs/04-data/DATA_MODEL.md §1.1.

    Update frequency: DAILY. JPL refreshes orbits as new observations
    arrive at MPC; daily is more than sufficient for our use case
    (Phase 1 batch ingestion; not real-time).
    """

    source_name = "jpl_sbdb_neos"
    source_url = SBDB_QUERY_URL
    update_frequency = Frequency.DAILY
    schema_version = "1.0"

    # Network retries: tenacity handles transient errors (5xx, timeouts).
    max_retries = 5
    retry_backoff_seconds = 2.0

    # HTTP timeout (seconds). SBDB bulk queries can be slow.
    request_timeout = 60.0

    def fetch(self, since: datetime | None = None) -> bytes:
        """Fetch all NEOs from JPL SBDB.

        Args:
            since: Ignored. SBDB query does not support incremental fetch
                via this API; we always pull a full snapshot. Caller is
                responsible for choosing fetch cadence.

        Returns:
            Raw JSON bytes from the SBDB query API.

        Raises:
            httpx.HTTPError: On HTTP failures (after retry exhaustion).
        """
        if since is not None:
            logger.warning(
                "JPL SBDB does not support incremental fetch via sbdb_query.api; "
                "ignoring `since` parameter. Pulling full NEO snapshot."
            )

        params = {
            "fields": SBDB_FIELDS,
            "sb-class": "ATE,APO,AMO,IEO",  # Aten, Apollo, Amor, Atira (all NEOs)
            # Note: "full-prec" returns higher-precision orbital elements
            "full-prec": "true",
        }

        logger.info("Fetching NEOs from JPL SBDB", extra={"params": params})

        # Use tenacity for retry; httpx for the actual request
        @retry(
            stop=stop_after_attempt(self.max_retries),
            wait=wait_exponential(multiplier=self.retry_backoff_seconds, max=30),
            retry=retry_if_exception_type(
                (httpx.HTTPStatusError, httpx.TimeoutException, httpx.NetworkError)
            ),
            reraise=True,
        )
        def _do_fetch() -> bytes:
            with httpx.Client(timeout=self.request_timeout) as client:
                response = client.get(SBDB_QUERY_URL, params=params)
                # Raise on 4xx/5xx so tenacity retries 5xx;
                # 4xx will fail-fast on second attempt (still retried but typically deterministic)
                response.raise_for_status()
                return response.content

        return _do_fetch()

    def parse(self, raw: bytes) -> pl.DataFrame:
        """Parse SBDB JSON response into a Polars DataFrame.

        SBDB returns JSON with structure:
            {
                "signature": {...},
                "fields": ["spkid", "full_name", ...],
                "data": [["20099942", "(99942) Apophis", ...], ...],
                "count": 36237
            }

        We convert this into a typed Polars DataFrame matching the
        neo_catalog schema.

        Args:
            raw: Raw JSON bytes from fetch().

        Returns:
            Polars DataFrame with one row per NEO.
        """
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"SBDB response not valid JSON: {exc}") from exc

        if "fields" not in payload or "data" not in payload:
            raise ValueError(
                f"SBDB response missing 'fields' or 'data' keys; got keys: {list(payload.keys())}"
            )

        fields = payload["fields"]
        rows = payload["data"]

        if not rows:
            raise ValueError("SBDB response contains zero rows")

        # Build dict-of-lists for Polars
        columns: dict[str, list[Any]] = {field: [] for field in fields}
        for row in rows:
            for field, value in zip(fields, row, strict=True):
                columns[field].append(value)

        df = pl.DataFrame(columns)

        # Type coercions: SBDB returns most numerics as strings
        numeric_cols = ("H", "diameter", "albedo", "a", "e", "i", "om", "w", "ma", "moid")
        for col in numeric_cols:
            if col in df.columns:
                df = df.with_columns(pl.col(col).cast(pl.Float64, strict=False).alias(col))

        # epoch is JD, parse as float
        if "epoch" in df.columns:
            df = df.with_columns(pl.col("epoch").cast(pl.Float64, strict=False).alias("epoch"))

        # neo / pha are Y/N strings; convert to bool
        for flag_col in ("neo", "pha"):
            if flag_col in df.columns:
                df = df.with_columns((pl.col(flag_col) == "Y").alias(flag_col))

        # Parse first_obs / last_obs as date strings (YYYY-MM-DD)
        for date_col in ("first_obs", "last_obs"):
            if date_col in df.columns:
                df = df.with_columns(
                    pl.col(date_col)
                    .str.strptime(pl.Date, format="%Y-%m-%d", strict=False)
                    .alias(date_col)
                )

        logger.info(
            "Parsed SBDB response",
            extra={"row_count": len(df), "column_count": len(df.columns)},
        )
        return df

    def validate(self, df: pl.DataFrame) -> ValidationReport:
        """Validate the parsed SBDB DataFrame.

        Checks:
            - Required columns present (spkid, full_name, neo, class)
            - Row count > 30,000 (current NEO catalog is ~36K)
            - All neo flags are True (we filtered to NEO classes)
            - Orbit class values are recognized
            - Eccentricity in [0, 1) for ellipses (warn on parabolic/hyperbolic)
            - Semi-major axis > 0
        """
        errors: list[str] = []
        warnings: list[str] = []

        required = {"spkid", "full_name", "neo", "class"}
        missing = required - set(df.columns)
        if missing:
            errors.append(f"Missing required columns: {sorted(missing)}")

        if len(df) < 30_000:
            warnings.append(
                f"NEO count {len(df)} below historical floor (~30K). "
                "Possible API change or partial response."
            )

        if "neo" in df.columns:
            non_neo = df.filter(~pl.col("neo")).height
            if non_neo > 0:
                warnings.append(
                    f"{non_neo} rows have neo=False despite querying NEO classes. "
                    "Possible JPL classification change."
                )

        if "class" in df.columns:
            valid_classes = {"ATE", "APO", "AMO", "IEO"}
            unknown = df.select(pl.col("class").unique()).to_series().to_list()
            unknown_set = set(unknown) - valid_classes
            if unknown_set:
                warnings.append(f"Unrecognized orbit classes: {sorted(unknown_set)}")

        if "e" in df.columns:
            non_elliptical = df.filter(pl.col("e") >= 1.0).height
            if non_elliptical > 0:
                warnings.append(f"{non_elliptical} objects with e ≥ 1.0 (parabolic/hyperbolic).")

        if "a" in df.columns:
            invalid_a = df.filter(pl.col("a") <= 0).height
            if invalid_a > 0:
                errors.append(f"{invalid_a} objects with a <= 0 (invalid).")

        return ValidationReport(
            passed=(len(errors) == 0),
            errors=tuple(errors),
            warnings=tuple(warnings),
            record_count=len(df),
            schema_version=self.schema_version,
        )
