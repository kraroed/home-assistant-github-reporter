"""Strict runtime validation for schema-v2 reports."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from .report import ReportValidationError, _validate_timestamp, _validate_version, _require_exact_keys

SCHEMA_ID_V2 = "urn:github:kraroed:home-assistant-github-reporter:report:2"
SCHEMA_VERSION_V2 = 2
# Benchmark-validated on HA Core 2026.11.0 and 2026.12.4; see the v2 design record.
MAX_ENTITY_COUNT = 20_000
_ENTITY_STATUSES = frozenset({"disabled", "collected", "failed"})
_FAILURE_REASONS = frozenset({"record_limit", "source_error"})
_SUMMARY_FIELDS = {"total_entities", "unavailable_entities", "unknown_entities", "other_entities"}


def validate_report_v2(document: Any) -> None:
    """Validate the closed v2 envelope and cross-field invariants."""
    if type(document) is not dict:
        raise ReportValidationError("report: expected object")

    coverage = document.get("source_coverage")
    status = None
    if type(coverage) is list and len(coverage) == 2 and type(coverage[1]) is dict:
        status = coverage[1].get("status")

    expected = {
        "schema_id", "schema_version", "report_id", "generated_at",
        "home_assistant", "reporter", "source_coverage", "omissions",
    }
    if status == "collected":
        expected.add("entity_health_summary")
    _require_exact_keys(document, expected, "report")

    if type(document["schema_id"]) is not str or document["schema_id"] != SCHEMA_ID_V2:
        raise ReportValidationError("schema_id: unsupported schema")
    version = document["schema_version"]
    if type(version) not in (int, float) or version != SCHEMA_VERSION_V2:
        raise ReportValidationError("schema_version: unsupported schema version")

    report_id = document["report_id"]
    if type(report_id) is not str:
        raise ReportValidationError("report_id: expected UUIDv4 string")
    try:
        parsed_id = UUID(report_id)
    except (ValueError, AttributeError) as err:
        raise ReportValidationError("report_id: expected UUIDv4 string") from err
    if parsed_id.version != 4 or str(parsed_id) != report_id.lower():
        raise ReportValidationError("report_id: expected canonical UUIDv4")

    _validate_timestamp(document["generated_at"])
    home_assistant = _require_exact_keys(document["home_assistant"], {"core_version"}, "home_assistant")
    _validate_version(home_assistant["core_version"], "home_assistant.core_version")
    reporter = _require_exact_keys(document["reporter"], {"integration_version"}, "reporter")
    _validate_version(reporter["integration_version"], "reporter.integration_version")

    if type(coverage) is not list or len(coverage) != 2:
        raise ReportValidationError("source_coverage: expected exactly two records")
    first = _require_exact_keys(coverage[0], {"source_id", "status"}, "source_coverage[0]")
    second = _require_exact_keys(coverage[1], {"source_id", "status"}, "source_coverage[1]")
    if first != {"source_id": "core_metadata", "status": "collected"}:
        raise ReportValidationError("source_coverage: invalid core metadata record")
    if type(second["source_id"]) is not str or second["source_id"] != "entity_health_summary":
        raise ReportValidationError("source_coverage: invalid entity health source")
    status = second["status"]
    if type(status) is not str or status not in _ENTITY_STATUSES:
        raise ReportValidationError("source_coverage: invalid entity health status")

    omissions = document["omissions"]
    if type(omissions) is not list:
        raise ReportValidationError("omissions: expected array")
    has_summary = "entity_health_summary" in document

    if status == "disabled":
        if has_summary or omissions:
            raise ReportValidationError("entity_health_summary: disabled source must have no payload or omission")
        return

    if status == "collected":
        if not has_summary or omissions:
            raise ReportValidationError("entity_health_summary: collected source requires payload and no omission")
        summary = _require_exact_keys(document["entity_health_summary"], _SUMMARY_FIELDS, "entity_health_summary")
        counts: dict[str, int] = {}
        for field in _SUMMARY_FIELDS:
            value = summary[field]
            if type(value) is not int or not 0 <= value <= MAX_ENTITY_COUNT:
                raise ReportValidationError(f"entity_health_summary.{field}: invalid count")
            counts[field] = value
        if counts["total_entities"] != counts["unavailable_entities"] + counts["unknown_entities"] + counts["other_entities"]:
            raise ReportValidationError("entity_health_summary: inconsistent totals")
        return

    if status == "failed":
        if has_summary or len(omissions) != 1:
            raise ReportValidationError("entity_health_summary: failed source requires one omission and no payload")
        omission = _require_exact_keys(omissions[0], {"source_id", "reason", "count"}, "omissions[0]")
        if (
            type(omission["source_id"]) is not str
            or omission["source_id"] != "entity_health_summary"
            or type(omission["reason"]) is not str
            or omission["reason"] not in _FAILURE_REASONS
            or type(omission["count"]) is not int
            or omission["count"] != 1
        ):
            raise ReportValidationError("omissions[0]: invalid entity health failure omission")
        return

    raise ReportValidationError("source_coverage: invalid entity health status")
