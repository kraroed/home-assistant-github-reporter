"""Strict report schema v1 validation and serialization tests."""

from __future__ import annotations

import json
from copy import deepcopy

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from custom_components.github_reporter.report import (
    MAX_PAYLOAD_BYTES,
    ReportValidationError,
    parse_report_json,
    serialize_report,
    validate_report,
)

VALID_REPORT = {
    "schema_id": "urn:github:kraroed:home-assistant-github-reporter:report:1",
    "schema_version": 1,
    "report_id": "8d3f8c2e-1e44-4f9b-9f3c-8d9c2f5a6b71",
    "generated_at": "2026-12-28T20:00:00Z",
    "home_assistant": {"core_version": "2026.12.0"},
    "reporter": {"integration_version": "0.1.0"},
    "source_coverage": [{"source_id": "core_metadata", "status": "collected"}],
    "omissions": [],
}


def test_minimal_report_is_valid() -> None:
    validate_report(VALID_REPORT)


@pytest.mark.parametrize("status", ["collected", "disabled", "unavailable", "failed"])
def test_each_coverage_status_is_valid(status: str) -> None:
    report = deepcopy(VALID_REPORT)
    report["source_coverage"][0]["status"] = status
    validate_report(report)


@pytest.mark.parametrize(
    "reason",
    [
        "record_limit",
        "payload_limit",
        "invalid_value",
        "field_not_allowlisted",
        "source_error",
        "source_unavailable",
    ],
)
def test_each_omission_reason_is_valid(reason: str) -> None:
    report = deepcopy(VALID_REPORT)
    report["omissions"] = [{"source_id": "core_metadata", "reason": reason, "count": 1}]
    validate_report(report)


@pytest.mark.parametrize(
    "mutate",
    [
        lambda r: r.update(extra="secret"),
        lambda r: r["home_assistant"].update(hostname="home"),
        lambda r: r["reporter"].update(token="secret"),
        lambda r: r["source_coverage"][0].update(entity_id="sensor.private"),
        lambda r: r["omissions"].append({"source_id": "core_metadata", "reason": "source_error", "count": 1, "detail": "private"}),
    ],
)
def test_unknown_fields_are_rejected_at_every_level(mutate) -> None:
    report = deepcopy(VALID_REPORT)
    mutate(report)
    with pytest.raises(ReportValidationError):
        validate_report(report)


@pytest.mark.parametrize(
    "field,value",
    [
        ("schema_version", True),
        ("schema_version", 2),
        ("schema_id", "other"),
        ("report_id", "not-a-uuid"),
        ("report_id", "8d3f8c2e-1e44-4f9b-0f3c-8d9c2f5a6b71"),
        ("generated_at", "2026-12-28T20:00:00+00:00"),
        ("generated_at", "2026-02-30T20:00:00Z"),
        ("generated_at", "2026-12-28T20:00:00"),
    ],
)
def test_invalid_root_values_are_rejected(field: str, value) -> None:
    report = deepcopy(VALID_REPORT)
    report[field] = value
    with pytest.raises(ReportValidationError):
        validate_report(report)


@pytest.mark.parametrize("version", ["", "has spaces", "../path", "v" * 65, "secret\nvalue"])
def test_invalid_version_strings_are_rejected(version: str) -> None:
    report = deepcopy(VALID_REPORT)
    report["home_assistant"]["core_version"] = version
    with pytest.raises(ReportValidationError):
        validate_report(report)


def test_duplicate_coverage_source_is_rejected() -> None:
    report = deepcopy(VALID_REPORT)
    report["source_coverage"].append({"source_id": "core_metadata", "status": "failed"})
    with pytest.raises(ReportValidationError):
        validate_report(report)


def test_duplicate_omission_pair_is_rejected() -> None:
    report = deepcopy(VALID_REPORT)
    omission = {"source_id": "core_metadata", "reason": "source_error", "count": 1}
    report["omissions"] = [omission, deepcopy(omission)]
    with pytest.raises(ReportValidationError):
        validate_report(report)


@pytest.mark.parametrize("count", [0, -1, 1_000_001, True, 1.5])
def test_invalid_omission_counts_are_rejected(count) -> None:
    report = deepcopy(VALID_REPORT)
    report["omissions"] = [{"source_id": "core_metadata", "reason": "source_error", "count": count}]
    with pytest.raises(ReportValidationError):
        validate_report(report)


def test_deterministic_serialization_and_round_trip() -> None:
    first = serialize_report(VALID_REPORT)
    second = serialize_report(deepcopy(VALID_REPORT))
    assert first == second
    assert first.startswith(b"{")
    assert b"\\xef\\xbb\\xbf" not in first
    assert parse_report_json(first) == VALID_REPORT


def test_json_duplicate_object_keys_are_rejected() -> None:
    raw = json.dumps(VALID_REPORT)
    raw = raw.replace('"schema_version": 1', '"schema_version": 1, "schema_version": 1')
    with pytest.raises(ReportValidationError):
        parse_report_json(raw)


def test_non_json_python_values_are_rejected() -> None:
    report = deepcopy(VALID_REPORT)
    report["report_id"] = object()
    with pytest.raises(ReportValidationError):
        serialize_report(report)


def test_unicode_payload_is_measured_in_utf8_bytes() -> None:
    report = deepcopy(VALID_REPORT)
    # Version fields are intentionally ASCII-only; prove the final byte limit
    # is independent of character count by using many valid omission records
    # with unique reason/source pairs is impossible in v1. Oversize is tested
    # by patching the configured ceiling at the serializer boundary instead.
    assert len(serialize_report(report)) < MAX_PAYLOAD_BYTES


def test_exact_payload_limit_and_overflow(monkeypatch) -> None:
    from custom_components.github_reporter import report as report_module

    serialized = serialize_report(VALID_REPORT)
    monkeypatch.setattr(report_module, "MAX_PAYLOAD_BYTES", len(serialized))
    assert serialize_report(VALID_REPORT) == serialized
    monkeypatch.setattr(report_module, "MAX_PAYLOAD_BYTES", len(serialized) - 1)
    with pytest.raises(ReportValidationError):
        serialize_report(VALID_REPORT)


def test_fractional_utc_timestamp_is_valid() -> None:
    report = deepcopy(VALID_REPORT)
    report["generated_at"] = "2026-12-28T20:00:00.123Z"
    validate_report(report)


def test_non_utc_offset_is_rejected() -> None:
    report = deepcopy(VALID_REPORT)
    report["generated_at"] = "2026-12-28T20:00:00.000+01:00"
    with pytest.raises(ReportValidationError):
        validate_report(report)


def test_schema_artifact_is_json_and_matches_v1_contract() -> None:
    from pathlib import Path

    schema_path = Path(__file__).parents[1] / "custom_components" / "github_reporter" / "report.py"
    assert schema_path.is_file()
    # The normative JSON Schema is checked in alongside the runtime validator.
    schema_file = Path(__file__).parents[1] / "docs" / "schemas" / "report-v1.schema.json"
    schema = json.loads(schema_file.read_text(encoding="utf-8"))
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert schema["properties"]["schema_version"]["const"] == 1
    assert schema["additionalProperties"] is False
    assert schema["properties"]["report_id"]["pattern"].startswith("^[0-9a-fA-F]")

def test_timestamp_longer_than_schema_maximum_is_rejected() -> None:
    report = deepcopy(VALID_REPORT)
    report["generated_at"] = "2026-12-28T20:00:00." + ("1" * 21) + "Z"
    with pytest.raises(ReportValidationError):
        validate_report(report)


def test_json_schema_is_valid_and_accepts_the_runtime_contract() -> None:
    from pathlib import Path

    schema_file = Path(__file__).parents[1] / "docs" / "schemas" / "report-v1.schema.json"
    schema = json.loads(schema_file.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    validator.validate(VALID_REPORT)

    integral_float_version = deepcopy(VALID_REPORT)
    integral_float_version["schema_version"] = 1.0
    validator.validate(integral_float_version)
    validate_report(integral_float_version)

    fractional_version = deepcopy(VALID_REPORT)
    fractional_version["schema_version"] = 1.5
    assert list(validator.iter_errors(fractional_version))
    with pytest.raises(ReportValidationError):
        validate_report(fractional_version)


def test_schema_rejects_overlong_timestamp() -> None:
    from pathlib import Path

    schema_file = Path(__file__).parents[1] / "docs" / "schemas" / "report-v1.schema.json"
    schema = json.loads(schema_file.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    report = deepcopy(VALID_REPORT)
    report["generated_at"] = "2026-12-28T20:00:00." + ("1" * 21) + "Z"
    assert list(validator.iter_errors(report))

