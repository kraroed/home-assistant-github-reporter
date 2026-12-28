"""Typed, allowlisted construction of Home Assistant Core report v1 documents.

The factory accepts only the two version strings approved by schema v1. It
never receives Home Assistant objects, config entries, registries, or provider
dictionaries. It remains separate from integration setup and GitHub transport.
"""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4

from .report import ReportV1, SCHEMA_ID, SCHEMA_VERSION, validate_report


def build_core_metadata_report(
    core_version: str,
    integration_version: str,
    *,
    generated_at: datetime | None = None,
    report_id: UUID | None = None,
) -> ReportV1:
    """Build and validate the minimal Core-metadata-only v1 report.

    The version strings must be supplied explicitly by a trusted caller from
    Home Assistant Core and this integration's manifest. Optional time and
    UUID inputs exist for deterministic tests; production callers omit them.
    """
    timestamp = generated_at if generated_at is not None else datetime.now(timezone.utc)
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise ValueError("generated_at must be timezone-aware")
    timestamp = timestamp.astimezone(timezone.utc)

    identifier = report_id if report_id is not None else uuid4()
    if not isinstance(identifier, UUID) or identifier.version != 4:
        raise ValueError("report_id must be a UUIDv4")

    document: ReportV1 = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "report_id": str(identifier),
        "generated_at": timestamp.isoformat(timespec="seconds").replace("+00:00", "Z"),
        "home_assistant": {"core_version": core_version},
        "reporter": {"integration_version": integration_version},
        "source_coverage": [{"source_id": "core_metadata", "status": "collected"}],
        "omissions": [],
    }
    validate_report(document)
    return document
