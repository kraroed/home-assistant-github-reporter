"""Strict, privacy-first validation and serialization for report schemas v1 and v2.

This module deliberately has no Home Assistant object access and no network
capabilities. Callers must construct a document from explicitly allowlisted
values before passing it here.
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from typing import Any, TypedDict
from uuid import UUID

SCHEMA_ID = "urn:github:kraroed:home-assistant-github-reporter:report:1"
SCHEMA_VERSION = 1
MAX_PAYLOAD_BYTES = 262_144
MAX_COVERAGE_ITEMS = 32
MAX_OMISSION_ITEMS = 64
MAX_OMISSION_COUNT = 1_000_000
MAX_VERSION_LENGTH = 64

COVERAGE_SOURCE_IDS = frozenset({"core_metadata"})
COVERAGE_STATUSES = frozenset({"collected", "disabled", "unavailable", "failed"})
OMISSION_REASONS = frozenset({
    "record_limit",
    "payload_limit",
    "invalid_value",
    "field_not_allowlisted",
    "source_error",
    "source_unavailable",
})

_VERSION_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.+_-]{0,63}$")
_TIMESTAMP_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$"
)




class CoverageRecord(TypedDict):
    """Allowlisted source coverage record."""

    source_id: str
    status: str


class OmissionRecord(TypedDict):
    """Allowlisted omission counter."""

    source_id: str
    reason: str
    count: int


class ReportV1(TypedDict):
    """Static type contract for the closed schema v1 document."""

    schema_id: str
    schema_version: int
    report_id: str
    generated_at: str
    home_assistant: dict[str, str]
    reporter: dict[str, str]
    source_coverage: list[CoverageRecord]
    omissions: list[OmissionRecord]


class ReportValidationError(ValueError):
    """A report violates a supported closed report schema contract."""


def _require_exact_keys(value: Any, expected: set[str], path: str) -> dict[str, Any]:
    if type(value) is not dict:
        raise ReportValidationError(f"{path}: expected object")
    actual = set(value)
    missing = expected - actual
    unknown = actual - expected
    if missing:
        raise ReportValidationError(f"{path}: missing required property")
    if unknown:
        raise ReportValidationError(f"{path}: unknown property")
    return value


def _validate_version(value: Any, path: str) -> None:
    if (
        type(value) is not str
        or not value
        or len(value) > MAX_VERSION_LENGTH
        or not _VERSION_RE.fullmatch(value)
    ):
        raise ReportValidationError(f"{path}: invalid version")


def _validate_timestamp(value: Any) -> None:
    if type(value) is not str or len(value) > 40 or not _TIMESTAMP_RE.fullmatch(value):
        raise ReportValidationError("generated_at: expected RFC 3339 UTC timestamp")
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as err:
        raise ReportValidationError("generated_at: invalid calendar timestamp") from err
    if parsed.utcoffset() is None or parsed.utcoffset().total_seconds() != 0:
        raise ReportValidationError("generated_at: timestamp must be UTC")


def _validate_report_v1(document: Any) -> None:
    """Validate a JSON-native report document against schema v1 and its invariants."""
    report = _require_exact_keys(
        document,
        {
            "schema_id",
            "schema_version",
            "report_id",
            "generated_at",
            "home_assistant",
            "reporter",
            "source_coverage",
            "omissions",
        },
        "report",
    )

    if report["schema_id"] != SCHEMA_ID or type(report["schema_id"]) is not str:
        raise ReportValidationError("schema_id: unsupported schema")
    if (
        type(report["schema_version"]) not in (int, float)
        or report["schema_version"] != SCHEMA_VERSION
    ):
        raise ReportValidationError("schema_version: unsupported schema version")

    report_id = report["report_id"]
    if type(report_id) is not str:
        raise ReportValidationError("report_id: expected UUIDv4 string")
    try:
        parsed_id = UUID(report_id)
    except (ValueError, AttributeError) as err:
        raise ReportValidationError("report_id: expected UUIDv4 string") from err
    if parsed_id.version != 4 or str(parsed_id) != report_id.lower():
        raise ReportValidationError("report_id: expected canonical UUIDv4")

    _validate_timestamp(report["generated_at"])

    home_assistant = _require_exact_keys(
        report["home_assistant"], {"core_version"}, "home_assistant"
    )
    _validate_version(home_assistant["core_version"], "home_assistant.core_version")

    reporter = _require_exact_keys(
        report["reporter"], {"integration_version"}, "reporter"
    )
    _validate_version(reporter["integration_version"], "reporter.integration_version")

    coverage = report["source_coverage"]
    if type(coverage) is not list or not 1 <= len(coverage) <= MAX_COVERAGE_ITEMS:
        raise ReportValidationError("source_coverage: invalid item count")
    seen_sources: set[str] = set()
    for index, item in enumerate(coverage):
        path = f"source_coverage[{index}]"
        record = _require_exact_keys(item, {"source_id", "status"}, path)
        source_id, status = record["source_id"], record["status"]
        if type(source_id) is not str or source_id not in COVERAGE_SOURCE_IDS:
            raise ReportValidationError(f"{path}.source_id: unsupported source")
        if type(status) is not str or status not in COVERAGE_STATUSES:
            raise ReportValidationError(f"{path}.status: unsupported status")
        if source_id in seen_sources:
            raise ReportValidationError(f"{path}.source_id: duplicate source")
        seen_sources.add(source_id)

    omissions = report["omissions"]
    if type(omissions) is not list or len(omissions) > MAX_OMISSION_ITEMS:
        raise ReportValidationError("omissions: invalid item count")
    seen_omissions: set[tuple[str, str]] = set()
    for index, item in enumerate(omissions):
        path = f"omissions[{index}]"
        record = _require_exact_keys(item, {"source_id", "reason", "count"}, path)
        source_id, reason, count = record["source_id"], record["reason"], record["count"]
        if type(source_id) is not str or source_id not in COVERAGE_SOURCE_IDS:
            raise ReportValidationError(f"{path}.source_id: unsupported source")
        if type(reason) is not str or reason not in OMISSION_REASONS:
            raise ReportValidationError(f"{path}.reason: unsupported reason")
        if type(count) is not int or not 1 <= count <= MAX_OMISSION_COUNT:
            raise ReportValidationError(f"{path}.count: invalid count")
        pair = (source_id, reason)
        if pair in seen_omissions:
            raise ReportValidationError(f"{path}: duplicate omission pair")
        seen_omissions.add(pair)



SCHEMA_ID_V2 = "urn:github:kraroed:home-assistant-github-reporter:report:2"
SCHEMA_VERSION_V2 = 2


def validate_report(document: Any) -> None:
    """Dispatch strict validation using the exact schema identity/version pair."""
    if type(document) is not dict:
        raise ReportValidationError("report: expected object")
    schema_id = document.get("schema_id")
    schema_version = document.get("schema_version")
    if type(schema_id) is not str:
        raise ReportValidationError("schema_id: unsupported schema")
    if type(schema_version) not in (int, float):
        raise ReportValidationError("schema_version: unsupported schema version")
    if schema_id == SCHEMA_ID and schema_version == SCHEMA_VERSION:
        _validate_report_v1(document)
        return
    if schema_id == SCHEMA_ID_V2 and schema_version == SCHEMA_VERSION_V2:
        from .report_v2 import validate_report_v2

        validate_report_v2(document)
        return
    raise ReportValidationError("schema_id/schema_version: unsupported or mismatched schema")


def _reject_duplicate_json_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ReportValidationError("JSON document contains duplicate object key")
        result[key] = value
    return result


def parse_report_json(payload: str | bytes) -> dict[str, Any]:
    """Parse and validate report JSON, rejecting duplicate object keys."""
    if type(payload) not in (str, bytes):
        raise ReportValidationError("payload: expected JSON text or bytes")
    try:
        document = json.loads(payload, object_pairs_hook=_reject_duplicate_json_keys)
    except ReportValidationError:
        raise
    except (json.JSONDecodeError, UnicodeDecodeError, TypeError) as err:
        raise ReportValidationError("payload: invalid JSON") from err
    validate_report(document)
    return document


def serialize_report(document: Any) -> bytes:
    """Validate and emit deterministic UTF-8 JSON within the strict byte ceiling."""
    validate_report(document)
    try:
        serialized = json.dumps(
            document,
            ensure_ascii=False,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
    except (TypeError, ValueError, UnicodeEncodeError) as err:
        raise ReportValidationError("report: cannot serialize as strict JSON") from err
    if len(serialized) > MAX_PAYLOAD_BYTES:
        raise ReportValidationError("report: serialized payload exceeds 256 KiB")
    return serialized
