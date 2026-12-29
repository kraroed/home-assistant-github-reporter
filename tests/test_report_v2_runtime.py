"""Runtime validation and schema dispatch tests for report schema v2."""

from __future__ import annotations

import json
from copy import deepcopy

import pytest

from custom_components.github_reporter.report import ReportValidationError, parse_report_json, serialize_report, validate_report
from custom_components.github_reporter.report_v2 import MAX_ENTITY_COUNT

V2_DISABLED = {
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


def collected() -> dict:
    report = deepcopy(V2_DISABLED)
    report["source_coverage"][1]["status"] = "collected"
    report["entity_health_summary"] = {
        "total_entities": 3,
        "unavailable_entities": 1,
        "unknown_entities": 1,
        "other_entities": 1,
    }
    return report


def failed(reason: str = "source_error") -> dict:
    report = deepcopy(V2_DISABLED)
    report["source_coverage"][1]["status"] = "failed"
    report["omissions"] = [
        {"source_id": "entity_health_summary", "reason": reason, "count": 1}
    ]
    return report


def test_v2_disabled_report_validates_and_round_trips() -> None:
    validate_report(V2_DISABLED)
    assert parse_report_json(serialize_report(V2_DISABLED)) == V2_DISABLED


def test_v2_collected_report_validates() -> None:
    validate_report(collected())


@pytest.mark.parametrize("reason", ["record_limit", "source_error"])
def test_v2_failed_report_validates(reason: str) -> None:
    validate_report(failed(reason))


@pytest.mark.parametrize(
    "schema_id,version",
    [
        ("urn:github:kraroed:home-assistant-github-reporter:report:1", 2),
        ("urn:github:kraroed:home-assistant-github-reporter:report:2", 1),
        ("urn:github:kraroed:home-assistant-github-reporter:report:3", 3),
        ("urn:github:kraroed:home-assistant-github-reporter:report:2", 2.5),
        ("urn:github:kraroed:home-assistant-github-reporter:report:2", True),
    ],
)
def test_unknown_or_mismatched_schema_pair_is_rejected(schema_id, version) -> None:
    report = deepcopy(V2_DISABLED)
    report["schema_id"] = schema_id
    report["schema_version"] = version
    with pytest.raises(ReportValidationError):
        validate_report(report)


def test_v2_schema_version_retains_integral_float_compatibility() -> None:
    report = deepcopy(V2_DISABLED)
    report["schema_version"] = 2.0
    validate_report(report)


@pytest.mark.parametrize("field,value", [
    ("total_entities", True),
    ("total_entities", 3.0),
    ("total_entities", -1),
    ("total_entities", MAX_ENTITY_COUNT + 1),
    ("unavailable_entities", 1.0),
    ("unknown_entities", False),
    ("other_entities", "1"),
])
def test_v2_entity_counts_require_bounded_python_integers(field, value) -> None:
    report = collected()
    report["entity_health_summary"][field] = value
    with pytest.raises(ReportValidationError):
        validate_report(report)


def test_v2_arithmetic_invariant_is_enforced() -> None:
    report = collected()
    report["entity_health_summary"]["total_entities"] = 4
    with pytest.raises(ReportValidationError):
        validate_report(report)


def test_v2_exact_cap_and_zero_counts_are_valid() -> None:
    report = collected()
    report["entity_health_summary"] = {
        "total_entities": MAX_ENTITY_COUNT,
        "unavailable_entities": MAX_ENTITY_COUNT,
        "unknown_entities": 0,
        "other_entities": 0,
    }
    validate_report(report)
    report["entity_health_summary"] = {
        "total_entities": 0,
        "unavailable_entities": 0,
        "unknown_entities": 0,
        "other_entities": 0,
    }
    validate_report(report)


@pytest.mark.parametrize("mutate", [
    lambda r: r["source_coverage"].reverse(),
    lambda r: r["source_coverage"].pop(),
    lambda r: r["source_coverage"].append({"source_id": "extra", "status": "collected"}),
    lambda r: r["source_coverage"][1].update(source_id="core_metadata"),
    lambda r: r.update(extra="not allowed"),
    lambda r: r["home_assistant"].update(hostname="private"),
])
def test_v2_closed_envelope_and_exact_coverage_are_enforced(mutate) -> None:
    report = deepcopy(V2_DISABLED)
    mutate(report)
    with pytest.raises(ReportValidationError):
        validate_report(report)


def test_v2_disabled_rejects_payload_or_omission() -> None:
    report = collected()
    report["source_coverage"][1]["status"] = "disabled"
    with pytest.raises(ReportValidationError):
        validate_report(report)
    report = failed()
    report["source_coverage"][1]["status"] = "disabled"
    with pytest.raises(ReportValidationError):
        validate_report(report)


def test_v2_collected_requires_payload_and_no_omission() -> None:
    report = deepcopy(V2_DISABLED)
    report["source_coverage"][1]["status"] = "collected"
    with pytest.raises(ReportValidationError):
        validate_report(report)
    report = collected()
    report["omissions"] = [{"source_id": "entity_health_summary", "reason": "source_error", "count": 1}]
    with pytest.raises(ReportValidationError):
        validate_report(report)


def test_v2_failed_requires_one_matching_shaped_omission_and_no_payload() -> None:
    report = deepcopy(V2_DISABLED)
    report["source_coverage"][1]["status"] = "failed"
    with pytest.raises(ReportValidationError):
        validate_report(report)
    report = failed()
    report["entity_health_summary"] = {
        "total_entities": 0,
        "unavailable_entities": 0,
        "unknown_entities": 0,
        "other_entities": 0,
    }
    with pytest.raises(ReportValidationError):
        validate_report(report)
    report = failed()
    report["omissions"][0]["count"] = 1.0
    with pytest.raises(ReportValidationError):
        validate_report(report)


def test_v2_rejects_unknown_omission_source_reason_and_extra_fields() -> None:
    for field, value in [("source_id", "core_metadata"), ("reason", "unknown")]:
        report = failed()
        report["omissions"][0][field] = value
        with pytest.raises(ReportValidationError):
            validate_report(report)
    report = failed()
    report["omissions"][0]["private"] = "data"
    with pytest.raises(ReportValidationError):
        validate_report(report)


def test_v2_duplicate_json_keys_are_rejected() -> None:
    raw = json.dumps(V2_DISABLED)
    raw = raw.replace('"schema_version": 2', '"schema_version": 2, "schema_version": 2')
    with pytest.raises(ReportValidationError):
        parse_report_json(raw)


def test_v1_report_remains_valid_and_serialization_is_unchanged() -> None:
    v1 = {
        "schema_id": "urn:github:kraroed:home-assistant-github-reporter:report:1",
        "schema_version": 1,
        "report_id": "8d3f8c2e-1e44-4f9b-9f3c-8d9c2f5a6b71",
        "generated_at": "2026-12-28T20:00:00Z",
        "home_assistant": {"core_version": "2026.12.0"},
        "reporter": {"integration_version": "0.1.0"},
        "source_coverage": [{"source_id": "core_metadata", "status": "collected"}],
        "omissions": [],
    }
    expected = (
        b'{"generated_at":"2026-12-28T20:00:00Z","home_assistant":{"core_version":"2026.12.0"},'
        b'"omissions":[],"report_id":"8d3f8c2e-1e44-4f9b-9f3c-8d9c2f5a6b71",'
        b'"reporter":{"integration_version":"0.1.0"},"schema_id":'
        b'"urn:github:kraroed:home-assistant-github-reporter:report:1",'
        b'"schema_version":1,"source_coverage":[{"source_id":"core_metadata","status":"collected"}]}'
    )
    assert serialize_report(v1) == expected
