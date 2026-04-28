"""Tests for JplSbdbConnector.

Network calls are mocked. A separate integration test (marked with
`@pytest.mark.network`) exercises the real JPL endpoint and is skipped
by default (run with `pytest -m network`).
"""

from __future__ import annotations

import json
from datetime import UTC
from pathlib import Path
from unittest.mock import patch

import polars as pl
import pytest

from neo_triage.ingestion.jpl import JplSbdbConnector

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

VALID_SBDB_RESPONSE = {
    "signature": {
        "source": "NASA/JPL Small-Body Database (SBDB)",
        "version": "1.0",
    },
    "fields": [
        "spkid",
        "full_name",
        "neo",
        "pha",
        "class",
        "H",
        "diameter",
        "albedo",
        "a",
        "e",
        "i",
        "om",
        "w",
        "ma",
        "moid",
        "epoch",
        "producer",
        "first_obs",
        "last_obs",
    ],
    "data": [
        # Realistic-ish row for (99942) Apophis
        [
            "20099942",
            "(99942) Apophis",
            "Y",
            "Y",
            "ATE",
            "19.7",
            "0.34",
            "0.23",
            "0.9224",
            "0.1914",
            "3.339",
            "204.46",
            "126.39",
            "180.00",
            "0.000254",
            "2460000.5",
            "JPL",
            "2004-03-15",
            "2024-12-01",
        ],
        # Bennu
        [
            "2101955",
            "(101955) Bennu",
            "Y",
            "Y",
            "APO",
            "20.4",
            "0.49",
            "0.044",
            "1.126",
            "0.204",
            "6.035",
            "2.06",
            "66.22",
            "100.0",
            "0.00207",
            "2460000.5",
            "JPL",
            "1999-09-11",
            "2024-12-01",
        ],
    ]
    + [
        # Pad to 30,001 rows so validation count check passes
        [
            f"200{i:08d}",
            f"(test {i})",
            "Y",
            "N",
            "AMO",
            "22.0",
            None,
            None,
            "1.5",
            "0.2",
            "10.0",
            "100.0",
            "100.0",
            "0.0",
            "0.05",
            "2460000.5",
            "MPC",
            "2020-01-01",
            "2024-01-01",
        ]
        for i in range(30_000)
    ],
    "count": 30_002,
}


@pytest.fixture
def valid_response_bytes() -> bytes:
    return json.dumps(VALID_SBDB_RESPONSE).encode()


@pytest.fixture
def small_response_bytes() -> bytes:
    """Small response (only 2 rows) — triggers the row-count warning."""
    payload = {**VALID_SBDB_RESPONSE, "data": VALID_SBDB_RESPONSE["data"][:2], "count": 2}
    return json.dumps(payload).encode()


# ---------------------------------------------------------------------------
# Unit tests for parse() — no network required
# ---------------------------------------------------------------------------


class TestParse:
    def test_parses_valid_response(self, tmp_path: Path, valid_response_bytes: bytes) -> None:
        connector = JplSbdbConnector(data_root=tmp_path)
        df = connector.parse(valid_response_bytes)
        assert len(df) == 30_002
        assert "spkid" in df.columns
        assert "full_name" in df.columns

    def test_parse_coerces_numeric_columns(
        self, tmp_path: Path, valid_response_bytes: bytes
    ) -> None:
        connector = JplSbdbConnector(data_root=tmp_path)
        df = connector.parse(valid_response_bytes)
        assert df["a"].dtype == pl.Float64
        assert df["e"].dtype == pl.Float64
        assert df["H"].dtype == pl.Float64
        # Apophis a value
        apophis = df.filter(pl.col("full_name") == "(99942) Apophis").row(0, named=True)
        assert apophis["a"] == pytest.approx(0.9224, rel=1e-3)

    def test_parse_converts_yn_flags_to_bool(
        self, tmp_path: Path, valid_response_bytes: bytes
    ) -> None:
        connector = JplSbdbConnector(data_root=tmp_path)
        df = connector.parse(valid_response_bytes)
        assert df["neo"].dtype == pl.Boolean
        assert df["pha"].dtype == pl.Boolean

    def test_parse_invalid_json_raises(self, tmp_path: Path) -> None:
        connector = JplSbdbConnector(data_root=tmp_path)
        with pytest.raises(ValueError, match="not valid JSON"):
            connector.parse(b"this is not json")

    def test_parse_missing_fields_key_raises(self, tmp_path: Path) -> None:
        connector = JplSbdbConnector(data_root=tmp_path)
        bad_response = json.dumps({"data": [[1, 2, 3]]}).encode()
        with pytest.raises(ValueError, match="missing"):
            connector.parse(bad_response)

    def test_parse_empty_data_raises(self, tmp_path: Path) -> None:
        connector = JplSbdbConnector(data_root=tmp_path)
        bad_response = json.dumps({"fields": ["a"], "data": [], "count": 0}).encode()
        with pytest.raises(ValueError, match="zero rows"):
            connector.parse(bad_response)


# ---------------------------------------------------------------------------
# Unit tests for validate()
# ---------------------------------------------------------------------------


class TestValidate:
    def test_validates_valid_dataframe(self, tmp_path: Path, valid_response_bytes: bytes) -> None:
        connector = JplSbdbConnector(data_root=tmp_path)
        df = connector.parse(valid_response_bytes)
        report = connector.validate(df)
        assert report.passed
        assert report.record_count == 30_002

    def test_warns_on_small_row_count(self, tmp_path: Path, small_response_bytes: bytes) -> None:
        connector = JplSbdbConnector(data_root=tmp_path)
        df = connector.parse(small_response_bytes)
        report = connector.validate(df)
        # Still passes (warning, not error)
        assert report.passed
        assert any("below historical floor" in w for w in report.warnings)

    def test_fails_when_required_columns_missing(self, tmp_path: Path) -> None:
        connector = JplSbdbConnector(data_root=tmp_path)
        # DataFrame without the required columns
        df = pl.DataFrame({"foo": [1], "bar": [2]})
        report = connector.validate(df)
        assert not report.passed
        assert any("Missing required columns" in e for e in report.errors)


# ---------------------------------------------------------------------------
# fetch() tests — HTTP mocked
# ---------------------------------------------------------------------------


class TestFetch:
    def test_fetch_returns_response_content(
        self, tmp_path: Path, valid_response_bytes: bytes
    ) -> None:
        connector = JplSbdbConnector(data_root=tmp_path)

        with patch("neo_triage.ingestion.jpl.sbdb.httpx.Client") as MockClient:
            mock_response = MockClient.return_value.__enter__.return_value.get.return_value
            mock_response.content = valid_response_bytes
            mock_response.raise_for_status.return_value = None

            result = connector.fetch()

        assert result == valid_response_bytes

    def test_fetch_warns_on_since_parameter(
        self, tmp_path: Path, valid_response_bytes: bytes, caplog: pytest.LogCaptureFixture
    ) -> None:
        connector = JplSbdbConnector(data_root=tmp_path)

        with patch("neo_triage.ingestion.jpl.sbdb.httpx.Client") as MockClient:
            mock_response = MockClient.return_value.__enter__.return_value.get.return_value
            mock_response.content = valid_response_bytes
            mock_response.raise_for_status.return_value = None

            from datetime import datetime

            connector.fetch(since=datetime.now(UTC))

        assert "does not support incremental fetch" in caplog.text


# ---------------------------------------------------------------------------
# End-to-end ingest() with mocked HTTP
# ---------------------------------------------------------------------------


class TestIngestEndToEnd:
    def test_full_ingest_pipeline(self, tmp_path: Path, valid_response_bytes: bytes) -> None:
        connector = JplSbdbConnector(data_root=tmp_path)

        with patch("neo_triage.ingestion.jpl.sbdb.httpx.Client") as MockClient:
            mock_response = MockClient.return_value.__enter__.return_value.get.return_value
            mock_response.content = valid_response_bytes
            mock_response.raise_for_status.return_value = None

            result = connector.ingest()

        assert result.path.exists()
        assert result.manifest_path.exists()
        assert result.record_count == 30_002

        # Read back and verify Apophis is present
        df = pl.read_parquet(result.path)
        apophis_count = df.filter(pl.col("full_name") == "(99942) Apophis").height
        assert apophis_count == 1


# ---------------------------------------------------------------------------
# Integration test (requires network) — opt-in
# ---------------------------------------------------------------------------


@pytest.mark.network
@pytest.mark.slow
def test_real_jpl_sbdb_integration(tmp_path: Path) -> None:
    """Hit the real JPL SBDB endpoint.

    Skipped by default. Run with `pytest -m network` to include.
    """
    connector = JplSbdbConnector(data_root=tmp_path)
    result = connector.ingest()
    assert result.record_count >= 30_000
