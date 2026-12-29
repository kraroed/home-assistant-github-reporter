"""Structural JSON Schema tests for the proposed schema-v2 report contract."""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker


SCHEMA_PATH = (
    Path(__file__).parents[1] / "docs" / "schemas" / "report-v2.schema.json"
)
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
FORMAT_CHECKER = FormatChecker()
VALIDATOR = Draft202012Validator(SCHEMA, format_checker=FORMAT_CHECKER)

VALID_V2_DISABLED = {
    "schema_id": "urn:github:kraroed:home-assistant-github-reporter:report:2",
    "schema_version": 2,
    "report_id": "8d3f8c2e-1e44-4f9b-9f3c-8d9c2f5a6b71",
    "generated_at": "2026-12-28T20:00:00Z",
    "home_assistant": {"core_version": "2026.12.0"},
    "reporter": {"integration_version": "0.1.0"},
    "source_coverage": [
        {"source_id": "core_metadata", "status": "collected"},
        {"source_id": "entity_health_summary", "status": "disabled"},
    ],
    "omissions": [],
}


def _collected_report() -> dict:
    report = deepcopy(VALID_V2_DISABLED)
    report["source_coverage"][1]["status"] = "collected"
    report["entity_health_summary"] = {
        "total_entities": 4,
        "unavailable_entities": 1,
        "unknown_entities": 1,
        "other_entities": 2,
    }
    return report


def _failed_report(reason: str = "source_error") -> dict:
    report = deepcopy(VALID_V2_DISABLED)
    report["source_coverage"][1]["status"] = "failed"
    report["omissions"] = [
        {"source_id": "entity_health_summary", "reason": reason, "count": 1}
    ]
    return report


def test_schema_is_valid_draft_2020_12() -> None:
    assert SCHEMA["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    Draft202012Validator.check_schema(SCHEMA)


def test_date_time_format_checker_is_installed_and_active() -> None:
    assert "date-time" in FORMAT_CHECKER.checkers
    invalid_calendar_timestamp = deepcopy(VALID_V2_DISABLED)
    invalid_calendar_timestamp["generated_at"] = "2026-02-30T20:00:00Z"
    assert list(VALIDATOR.iter_errors(invalid_calendar_timestamp))


def test_disabled_report_is_valid_without_payload_or_omission() -> None:
    VALIDATOR.validate(VALID_V2_DISABLED)


def test_collected_report_is_valid_with_aggregate_payload() -> None:
    VALIDATOR.validate(_collected_report())


@pytest.mark.parametrize("reason", ["record_limit", "source_error"])
def test_failed_report_is_valid_with_one_controlled_omission(reason: str) -> None:
    VALIDATOR.validate(_failed_report(reason))


@pytest.mark.parametrize(
    "mutate",
    [
        lambda r: r.update(extra="private"),
        lambda r: r["home_assistant"].update(hostname="home"),
        lambda r: r["reporter"].update(token="secret"),
        lambda r: r["source_coverage"][1].update(entity_id="sensor.private"),
        lambda r: r["omissions"].append(
            {
                "source_id": "entity_health_summary",
                "reason": "source_error",
                "count": 1,
                "detail": "private",
            }
        ),
        lambda r: r["entity_health_summary"].update(entity_id="sensor.private"),
    ],
)
def test_unknown_properties_are_rejected(mutate) -> None:
    report = _collected_report()
    mutate(report)
    assert list(VALIDATOR.iter_errors(report))


@pytest.mark.parametrize(
    "mutate",
    [
        lambda r: r["source_coverage"].reverse(),
        lambda r: r["source_coverage"].pop(),
        lambda r: r["source_coverage"].append(
            {"source_id": "other", "status": "collected"}
        ),
        lambda r: r["source_coverage"][1].update(status="unknown"),
        lambda r: r.update(schema_version=3),
        lambda r: r.update(
            schema_id="urn:github:kraroed:home-assistant-github-reporter:report:1"
        ),
    ],
)
def test_invalid_schema_identity_and_coverage_are_rejected(mutate) -> None:
    report = deepcopy(VALID_V2_DISABLED)
    mutate(report)
    assert list(VALIDATOR.iter_errors(report))


def test_disabled_status_rejects_payload_and_omission() -> None:
    report = _collected_report()
    report["source_coverage"][1]["status"] = "disabled"
    assert list(VALIDATOR.iter_errors(report))

    report = _failed_report()
    report["source_coverage"][1]["status"] = "disabled"
    assert list(VALIDATOR.iter_errors(report))


def test_collected_status_requires_payload_and_forbids_omission() -> None:
    report = deepcopy(VALID_V2_DISABLED)
    report["source_coverage"][1]["status"] = "collected"
    assert list(VALIDATOR.iter_errors(report))

    report = _collected_report()
    report["omissions"] = [
        {"source_id": "entity_health_summary", "reason": "source_error", "count": 1}
    ]
    assert list(VALIDATOR.iter_errors(report))


def test_failed_status_requires_omission_and_forbids_payload() -> None:
    report = deepcopy(VALID_V2_DISABLED)
    report["source_coverage"][1]["status"] = "failed"
    assert list(VALIDATOR.iter_errors(report))

    report = _failed_report()
    report["entity_health_summary"] = {
        "total_entities": 0,
        "unavailable_entities": 0,
        "unknown_entities": 0,
        "other_entities": 0,
    }
    assert list(VALIDATOR.iter_errors(report))


@pytest.mark.parametrize("reason", ["record_limit", "source_error"])
def test_failed_status_rejects_multiple_omissions(reason: str) -> None:
    report = _failed_report(reason)
    report["omissions"].append(
        {"source_id": "entity_health_summary", "reason": reason, "count": 1}
    )
    assert list(VALIDATOR.iter_errors(report))


@pytest.mark.parametrize(
    "field,value",
    [
        ("total_entities", -1),
        ("total_entities", 20_001),
        ("total_entities", True),
        ("unavailable_entities", 1.5),
        ("unknown_entities", "1"),
        ("other_entities", None),
    ],
)
def test_entity_count_types_and_bounds_are_enforced(field: str, value) -> None:
    report = _collected_report()
    report["entity_health_summary"][field] = value
    assert list(VALIDATOR.iter_errors(report))


def test_schema_preserves_documented_integral_number_semantics() -> None:
    # JSON Schema's integer type and numeric const equality accept integral
    # floats. Runtime validation is deliberately stricter for entity counts
    # and omission count, while schema_version follows v1-compatible behavior.
    report = _collected_report()
    report["schema_version"] = 2.0
    report["entity_health_summary"]["total_entities"] = 4.0
    assert not list(VALIDATOR.iter_errors(report))

    failed = _failed_report("record_limit")
    failed["schema_version"] = 2.0
    failed["omissions"][0]["count"] = 1.0
    assert not list(VALIDATOR.iter_errors(failed))


@pytest.mark.parametrize(
    "timestamp",
    [
        "2026-02-30T20:00:00Z",
        "2026-12-28T20:00:00+00:00",
        "2026-12-28T20:00:00",
        "2026-12-28T20:00:00.123456789012345678901Z",
    ],
)
def test_invalid_timestamp_forms_are_rejected(timestamp: str) -> None:
    report = deepcopy(VALID_V2_DISABLED)
    report["generated_at"] = timestamp
    assert list(VALIDATOR.iter_errors(report))
