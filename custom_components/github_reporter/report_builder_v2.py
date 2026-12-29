"""Typed, allowlisted construction of schema-v2 reports."""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4

from .entity_health import (
    EntityHealthOutcome,
    EntityHealthRecordLimit,
    EntityHealthSourceError,
    EntityHealthSuccess,
)
from .report import SCHEMA_ID_V2, SCHEMA_VERSION_V2, validate_report


def build_report_v2(
    core_version: str,
    integration_version: str,
    *,
    entity_health: EntityHealthOutcome | None = None,
    generated_at: datetime | None = None,
    report_id: UUID | None = None,
) -> dict[str, object]:
    """Build v2 from trusted version strings and one closed typed outcome.

    None means the optional source was explicitly disabled. Failure mapping
    follows the outcome type; exception text and partial counts are never read.
    """
    timestamp = generated_at if generated_at is not None else datetime.now(timezone.utc)
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise ValueError("generated_at must be timezone-aware")
    timestamp = timestamp.astimezone(timezone.utc)

    identifier = report_id if report_id is not None else uuid4()
    if not isinstance(identifier, UUID) or identifier.version != 4:
        raise ValueError("report_id must be a UUIDv4")

    document: dict[str, object] = {
        "schema_id": SCHEMA_ID_V2,
        "schema_version": SCHEMA_VERSION_V2,
        "report_id": str(identifier),
        "generated_at": timestamp.isoformat(timespec="seconds").replace("+00:00", "Z"),
        "home_assistant": {"core_version": core_version},
        "reporter": {"integration_version": integration_version},
        "source_coverage": [
            {"source_id": "core_metadata", "status": "collected"},
        ],
        "omissions": [],
    }

    coverage = document["source_coverage"]
    omissions = document["omissions"]
    assert isinstance(coverage, list)
    assert isinstance(omissions, list)

    if entity_health is None:
        coverage.append({"source_id": "entity_health_summary", "status": "disabled"})
    elif isinstance(entity_health, EntityHealthSuccess):
        counts = entity_health.counts
        coverage.append({"source_id": "entity_health_summary", "status": "collected"})
        document["entity_health_summary"] = {
            "total_entities": counts.total_entities,
            "unavailable_entities": counts.unavailable_entities,
            "unknown_entities": counts.unknown_entities,
            "other_entities": counts.other_entities,
        }
    elif isinstance(entity_health, EntityHealthRecordLimit):
        coverage.append({"source_id": "entity_health_summary", "status": "failed"})
        omissions.append({
            "source_id": "entity_health_summary",
            "reason": "record_limit",
            "count": 1,
        })
    elif isinstance(entity_health, EntityHealthSourceError):
        coverage.append({"source_id": "entity_health_summary", "status": "failed"})
        omissions.append({
            "source_id": "entity_health_summary",
            "reason": "source_error",
            "count": 1,
        })
    else:
        raise TypeError("entity_health must be a supported typed outcome or None")

    validate_report(document)
    return document
