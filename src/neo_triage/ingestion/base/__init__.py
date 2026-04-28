"""Base abstractions for ingestion connectors.

See connector.py for the Connector ABC and supporting types.
"""

from neo_triage.ingestion.base.connector import (
    Connector,
    Frequency,
    IngestionError,
    IngestionResult,
    ValidationReport,
)

__all__ = [
    "Connector",
    "Frequency",
    "IngestionError",
    "IngestionResult",
    "ValidationReport",
]
