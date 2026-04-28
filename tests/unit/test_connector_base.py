"""Tests for the Connector ABC base class.

Verifies the contract: subclass must declare metadata, fetch/parse/validate
must be implemented, ingest() orchestrates correctly, manifest is written.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import polars as pl
import pytest

from neo_triage.ingestion.base import (
    Connector,
    Frequency,
    IngestionError,
    ValidationReport,
)


class _SuccessfulFakeConnector(Connector):
    """Test double: always succeeds."""

    source_name = "test_success"
    source_url = "https://example.com/test"
    update_frequency = Frequency.MANUAL

    def fetch(self, since: datetime | None = None) -> bytes:
        return b'{"value": 42}'

    def parse(self, raw: bytes) -> pl.DataFrame:
        return pl.DataFrame({"value": [42]})

    def validate(self, df: pl.DataFrame) -> ValidationReport:
        return ValidationReport(
            passed=True,
            record_count=len(df),
            schema_version=self.schema_version,
        )


class _FailingValidationConnector(Connector):
    """Test double: parse succeeds, validation fails."""

    source_name = "test_validation_fail"
    source_url = "https://example.com/test"
    update_frequency = Frequency.MANUAL

    def fetch(self, since: datetime | None = None) -> bytes:
        return b'{"value": -1}'

    def parse(self, raw: bytes) -> pl.DataFrame:
        return pl.DataFrame({"value": [-1]})

    def validate(self, df: pl.DataFrame) -> ValidationReport:
        return ValidationReport(
            passed=False,
            errors=("Negative value not allowed",),
            record_count=len(df),
        )


class _EmptyFetchConnector(Connector):
    """Test double: fetch returns empty bytes."""

    source_name = "test_empty_fetch"
    source_url = "https://example.com/test"
    update_frequency = Frequency.MANUAL

    def fetch(self, since: datetime | None = None) -> bytes:
        return b""

    def parse(self, raw: bytes) -> pl.DataFrame:
        raise NotImplementedError("Should not be called")

    def validate(self, df: pl.DataFrame) -> ValidationReport:
        raise NotImplementedError("Should not be called")


class _EmptyParseConnector(Connector):
    """Test double: parse returns empty DataFrame."""

    source_name = "test_empty_parse"
    source_url = "https://example.com/test"
    update_frequency = Frequency.MANUAL

    def fetch(self, since: datetime | None = None) -> bytes:
        return b'{"data": []}'

    def parse(self, raw: bytes) -> pl.DataFrame:
        return pl.DataFrame()

    def validate(self, df: pl.DataFrame) -> ValidationReport:
        raise NotImplementedError("Should not be called")


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestConnectorMetadataValidation:
    """Subclasses must declare source_name and source_url."""

    def test_missing_source_name_raises(self, tmp_path: Path) -> None:
        class BadConnector(Connector):
            # source_name intentionally not set
            source_url = "https://example.com"

            def fetch(self, since: datetime | None = None) -> bytes:
                return b""

            def parse(self, raw: bytes) -> pl.DataFrame:
                return pl.DataFrame()

            def validate(self, df: pl.DataFrame) -> ValidationReport:
                return ValidationReport(passed=True)

        with pytest.raises(ValueError, match="source_name"):
            BadConnector(data_root=tmp_path)

    def test_missing_source_url_raises(self, tmp_path: Path) -> None:
        class BadConnector(Connector):
            source_name = "bad"
            # source_url intentionally not set

            def fetch(self, since: datetime | None = None) -> bytes:
                return b""

            def parse(self, raw: bytes) -> pl.DataFrame:
                return pl.DataFrame()

            def validate(self, df: pl.DataFrame) -> ValidationReport:
                return ValidationReport(passed=True)

        with pytest.raises(ValueError, match="source_url"):
            BadConnector(data_root=tmp_path)


class TestSuccessfulIngestion:
    """End-to-end: a connector that returns valid data writes Parquet + manifest."""

    def test_ingest_returns_path(self, tmp_path: Path) -> None:
        connector = _SuccessfulFakeConnector(data_root=tmp_path)
        result = connector.ingest()
        assert result.path.exists()
        assert result.path.suffix == ".parquet"

    def test_ingest_writes_correct_data(self, tmp_path: Path) -> None:
        connector = _SuccessfulFakeConnector(data_root=tmp_path)
        result = connector.ingest()
        df = pl.read_parquet(result.path)
        assert df.shape == (1, 1)
        assert df.item(0, "value") == 42

    def test_ingest_writes_manifest(self, tmp_path: Path) -> None:
        connector = _SuccessfulFakeConnector(data_root=tmp_path)
        result = connector.ingest()
        assert result.manifest_path.exists()

        manifest = json.loads(result.manifest_path.read_text())
        assert manifest["source_name"] == "test_success"
        assert manifest["source_url"] == "https://example.com/test"
        assert manifest["record_count"] == 1
        assert manifest["raw_size_bytes"] == len(b'{"value": 42}')
        assert "raw_sha256" in manifest
        assert len(manifest["raw_sha256"]) == 64  # hex SHA-256
        assert manifest["validation"]["passed"] is True

    def test_ingest_path_is_versioned(self, tmp_path: Path) -> None:
        """Verify path follows v=YYYY-MM-DD convention."""
        connector = _SuccessfulFakeConnector(data_root=tmp_path)
        result = connector.ingest()
        # Path should be: data_root / raw / source_name / v=YYYY-MM-DD / data.parquet
        assert result.path.parent.name.startswith("v=")
        version_str = result.path.parent.name.removeprefix("v=")
        # Must be parseable as a date
        datetime.strptime(version_str, "%Y-%m-%d")

    def test_ingest_records_duration(self, tmp_path: Path) -> None:
        connector = _SuccessfulFakeConnector(data_root=tmp_path)
        result = connector.ingest()
        assert result.duration_seconds >= 0
        # Should be very fast for a fake
        assert result.duration_seconds < 5.0


class TestFailureModes:
    """Various failure modes should raise IngestionError."""

    def test_validation_failure_raises(self, tmp_path: Path) -> None:
        connector = _FailingValidationConnector(data_root=tmp_path)
        with pytest.raises(IngestionError, match="validation failed"):
            connector.ingest()

    def test_validation_failure_includes_report(self, tmp_path: Path) -> None:
        connector = _FailingValidationConnector(data_root=tmp_path)
        try:
            connector.ingest()
        except IngestionError as exc:
            assert exc.report is not None
            assert "Negative value not allowed" in exc.report.errors

    def test_empty_fetch_raises(self, tmp_path: Path) -> None:
        connector = _EmptyFetchConnector(data_root=tmp_path)
        with pytest.raises(IngestionError, match="empty"):
            connector.ingest()

    def test_empty_parse_raises(self, tmp_path: Path) -> None:
        connector = _EmptyParseConnector(data_root=tmp_path)
        with pytest.raises(IngestionError, match="empty"):
            connector.ingest()

    def test_validation_failure_does_not_write_parquet(self, tmp_path: Path) -> None:
        connector = _FailingValidationConnector(data_root=tmp_path)
        try:
            connector.ingest()
        except IngestionError:
            pass

        # No Parquet should exist in the connector's raw dir
        raw_dir = tmp_path / "raw" / connector.source_name
        if raw_dir.exists():
            parquet_files = list(raw_dir.rglob("*.parquet"))
            assert parquet_files == []


class TestProvenance:
    """The provenance manifest must be deterministic and complete."""

    def test_manifest_includes_required_fields(self, tmp_path: Path) -> None:
        connector = _SuccessfulFakeConnector(data_root=tmp_path)
        result = connector.ingest()
        manifest = json.loads(result.manifest_path.read_text())

        required_keys = {
            "source_name",
            "source_url",
            "retrieval_timestamp_utc",
            "raw_sha256",
            "raw_size_bytes",
            "record_count",
            "schema_version",
            "connector_class",
            "validation",
        }
        assert required_keys <= set(manifest.keys())

    def test_manifest_timestamp_is_utc(self, tmp_path: Path) -> None:
        connector = _SuccessfulFakeConnector(data_root=tmp_path)
        result = connector.ingest()
        manifest = json.loads(result.manifest_path.read_text())

        # Should be ISO 8601 with timezone
        ts = datetime.fromisoformat(manifest["retrieval_timestamp_utc"])
        assert ts.tzinfo is not None
        # And close to now
        delta = abs((datetime.now(UTC) - ts).total_seconds())
        assert delta < 60


class TestValidationReport:
    """ValidationReport behaves like a bool and carries diagnostic info."""

    def test_passing_report_is_truthy(self) -> None:
        report = ValidationReport(passed=True)
        assert bool(report) is True

    def test_failing_report_is_falsy(self) -> None:
        report = ValidationReport(passed=False, errors=("oops",))
        assert bool(report) is False

    def test_report_is_immutable(self) -> None:
        report = ValidationReport(passed=True)
        with pytest.raises(Exception):  # FrozenInstanceError or AttributeError
            report.passed = False  # type: ignore[misc]
