"""Base abstractions for data ingestion connectors.

This module defines the contract every ingestion connector must implement,
per TDD §5.1. Connectors fetch data from external sources (MPC, JPL, NEOWISE,
NASA DONKI, NOAA SWPC), parse to normalized DataFrames, validate, and store
in the Parquet lakehouse with provenance manifests.

References:
    - docs/02-design/TDD.md §5.1 (Ingestion Layer)
    - docs/04-data/INGESTION.md (data sources catalog)
    - docs/04-data/LINEAGE.md (provenance tracking)
"""

from __future__ import annotations

import enum
import hashlib
import json
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import polars as pl

logger = logging.getLogger(__name__)


class Frequency(enum.Enum):
    """How often a data source should be refreshed.

    Per TDD §5.1, connectors declare their natural update cadence so the
    pipeline scheduler can respect it. ONCE is for static reference data
    (e.g., NEOWISE PDS archive); MANUAL means human-triggered ingestion.
    """

    MANUAL = "manual"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    ONCE = "once"


@dataclass(frozen=True)
class ValidationReport:
    """Result of validating a parsed DataFrame.

    A validation must produce a report whether or not it passes; failures
    do not raise here — the caller (typically Connector.ingest) decides
    how to handle them. This separation lets us collect multiple validation
    reports for diagnostic purposes (e.g., schema + semantic + crossref).

    Attributes:
        passed: True if validation succeeded.
        errors: List of error messages (empty if passed).
        warnings: Non-fatal issues that don't block ingestion.
        record_count: Number of records validated.
        schema_version: Schema version applied.
    """

    passed: bool
    errors: tuple[str, ...] = field(default_factory=tuple)
    warnings: tuple[str, ...] = field(default_factory=tuple)
    record_count: int = 0
    schema_version: str = ""

    def __bool__(self) -> bool:
        """Truthy iff validation passed."""
        return self.passed


@dataclass(frozen=True)
class IngestionResult:
    """Outcome of a successful Connector.ingest() call.

    Attributes:
        path: Filesystem path where Parquet was written.
        report: Validation report (always passing if we got here).
        record_count: Number of records ingested.
        manifest_path: Path to the sidecar provenance manifest.
        duration_seconds: Wall-clock time for the ingest.
    """

    path: Path
    report: ValidationReport
    record_count: int
    manifest_path: Path
    duration_seconds: float


class IngestionError(Exception):
    """Raised when ingestion fails after all retries.

    Validation failures, persistent network errors, and schema violations
    all surface as IngestionError. The wrapped report (if any) carries
    context.
    """

    def __init__(self, message: str, report: ValidationReport | None = None) -> None:
        """Initialise with a human-readable message and optional validation report."""
        super().__init__(message)
        self.report = report


class Connector(ABC):
    """Abstract base class for all data ingestion connectors.

    Every external data source (MPC MPCORB, JPL SBDB, NEOWISE PDS, etc.)
    implements this interface. The default ingest() orchestrates the
    fetch → parse → validate → store → record_provenance pipeline; subclasses
    implement only the source-specific methods.

    Subclass responsibilities:
        - Set class-level attributes (source_name, source_url, update_frequency)
        - Implement fetch(): retrieve raw bytes
        - Implement parse(): convert raw bytes to a normalized Polars DataFrame
        - Implement validate(): run schema + semantic checks
        - Optionally override store() and record_provenance() if defaults
          don't fit (e.g., partitioned writes, custom manifest fields).

    Example:
        >>> class JplSbdbConnector(Connector):
        ...     source_name = "jpl_sbdb_neos"
        ...     source_url = "https://ssd-api.jpl.nasa.gov/sbdb_query.api"
        ...     update_frequency = Frequency.DAILY
        ...
        ...     def fetch(self, since=None): ...
        ...     def parse(self, raw): ...
        ...     def validate(self, df): ...
        >>>
        >>> result = JplSbdbConnector(data_root=Path("data/")).ingest()

    References:
        - TDD §5.1 (full connector contract)
        - docs/04-data/INGESTION.md (catalog of sources)
        - ADR-002 (Parquet lakehouse)
        - ADR-005 (no pickle in artifacts)
    """

    # Subclasses MUST override these
    source_name: str = ""
    source_url: str = ""
    update_frequency: Frequency = Frequency.MANUAL

    # Subclasses MAY override
    schema_version: str = "1.0"
    max_retries: int = 5
    retry_backoff_seconds: float = 2.0

    def __init__(self, data_root: Path) -> None:
        """Initialize the connector.

        Args:
            data_root: Root directory of the Parquet lakehouse. The connector
                will write to ``data_root / "raw" / source_name / "v=<date>"``.
        """
        if not self.source_name:
            raise ValueError(f"{type(self).__name__} must set class attribute `source_name`.")
        if not self.source_url:
            raise ValueError(f"{type(self).__name__} must set class attribute `source_url`.")

        self.data_root = data_root
        self.raw_dir = data_root / "raw" / self.source_name

    @abstractmethod
    def fetch(self, since: datetime | None = None) -> bytes:
        """Retrieve raw bytes from the source.

        Args:
            since: If provided, fetch only data updated after this timestamp.
                Connectors that don't support incremental fetch ignore this.

        Returns:
            Raw bytes (CSV, JSON, binary archive, etc.). Never returns empty;
            empty results should raise IngestionError.

        Raises:
            IngestionError: If fetch fails after all retries.
        """
        ...

    @abstractmethod
    def parse(self, raw: bytes) -> pl.DataFrame:
        """Parse raw bytes into a normalized Polars DataFrame.

        The DataFrame schema must match this connector's declared schema
        (see ``docs/04-data/DATA_MODEL.md``). Type coercions and column
        renames belong here.

        Args:
            raw: Bytes returned from fetch().

        Returns:
            Polars DataFrame with normalized schema.
        """
        ...

    @abstractmethod
    def validate(self, df: pl.DataFrame) -> ValidationReport:
        """Run schema and semantic validation on a parsed DataFrame.

        At minimum, validate must check:
            - Required columns present
            - Column types match schema
            - No nulls in NOT NULL columns
            - Record count > 0

        Connectors should add source-specific checks (e.g., orbital
        element ranges, observatory code validity, magnitude bounds).

        Args:
            df: DataFrame from parse().

        Returns:
            ValidationReport. report.passed=False does not raise; the
            caller decides how to handle.
        """
        ...

    def store(self, df: pl.DataFrame, version: str | None = None) -> Path:
        """Write the validated DataFrame to the Parquet lakehouse.

        Default implementation writes to
        ``data_root/raw/{source_name}/v={version}/data.parquet``
        with zstd compression (level 3 per TDD §5.2).

        Args:
            df: Validated DataFrame.
            version: Version label; defaults to today's UTC date.

        Returns:
            Path to the written Parquet file.
        """
        if version is None:
            version = datetime.now(UTC).strftime("%Y-%m-%d")

        version_dir = self.raw_dir / f"v={version}"
        version_dir.mkdir(parents=True, exist_ok=True)

        path = version_dir / "data.parquet"

        # Atomic write: write to temp, then rename
        tmp_path = path.with_suffix(".parquet.tmp")
        df.write_parquet(tmp_path, compression="zstd", compression_level=3)
        tmp_path.rename(path)

        logger.info(
            "Wrote Parquet",
            extra={
                "connector": self.source_name,
                "path": str(path),
                "rows": len(df),
                "size_bytes": path.stat().st_size,
            },
        )
        return path

    def record_provenance(
        self,
        path: Path,
        raw: bytes,
        df: pl.DataFrame,
        report: ValidationReport,
    ) -> Path:
        """Write provenance manifest sidecar.

        The manifest is JSON (per ADR-005, no pickle) with:
            - Source URL and retrieval timestamp
            - SHA-256 of raw bytes
            - Record count
            - Schema version
            - Connector class + git commit (if available)

        Args:
            path: Path to the Parquet file.
            raw: Raw bytes (for checksum).
            df: Parsed DataFrame.
            report: Validation report.

        Returns:
            Path to the manifest file.
        """
        manifest_path = path.parent / "_manifest.json"

        manifest: dict[str, Any] = {
            "source_name": self.source_name,
            "source_url": self.source_url,
            "retrieval_timestamp_utc": datetime.now(UTC).isoformat(),
            "raw_sha256": hashlib.sha256(raw).hexdigest(),
            "raw_size_bytes": len(raw),
            "record_count": len(df),
            "schema_version": self.schema_version,
            "connector_class": type(self).__name__,
            "validation": {
                "passed": report.passed,
                "warnings": list(report.warnings),
            },
        }

        # Atomic write
        tmp_path = manifest_path.with_suffix(".json.tmp")
        tmp_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
        tmp_path.rename(manifest_path)

        return manifest_path

    def ingest(self, since: datetime | None = None) -> IngestionResult:
        """Run the full pipeline: fetch → parse → validate → store → manifest.

        Args:
            since: Forwarded to fetch().

        Returns:
            IngestionResult with path, report, count, and timing.

        Raises:
            IngestionError: On any failure (network, parse, validation).
        """
        import time

        start = time.monotonic()

        logger.info("Ingestion starting", extra={"connector": self.source_name})

        # Step 1: fetch
        try:
            raw = self.fetch(since=since)
        except Exception as exc:
            raise IngestionError(f"{self.source_name}: fetch failed: {exc}") from exc

        if not raw:
            raise IngestionError(f"{self.source_name}: fetch returned empty bytes")

        # Step 2: parse
        try:
            df = self.parse(raw)
        except Exception as exc:
            raise IngestionError(f"{self.source_name}: parse failed: {exc}") from exc

        if df.is_empty():
            raise IngestionError(f"{self.source_name}: parsed DataFrame is empty")

        # Step 3: validate
        report = self.validate(df)
        if not report.passed:
            raise IngestionError(
                f"{self.source_name}: validation failed with {len(report.errors)} errors",
                report=report,
            )

        # Step 4: store
        path = self.store(df)

        # Step 5: provenance
        manifest_path = self.record_provenance(path, raw, df, report)

        duration = time.monotonic() - start

        logger.info(
            "Ingestion complete",
            extra={
                "connector": self.source_name,
                "duration_seconds": duration,
                "rows": len(df),
                "path": str(path),
            },
        )

        return IngestionResult(
            path=path,
            report=report,
            record_count=len(df),
            manifest_path=manifest_path,
            duration_seconds=duration,
        )
