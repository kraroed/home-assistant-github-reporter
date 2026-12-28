"""Tests for typed Home Assistant Core report construction."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import UUID

import pytest

from custom_components.github_reporter.report import ReportValidationError
from custom_components.github_reporter.report_builder import build_core_metadata_report


FIXED_ID = UUID("8d3f8c2e-1e44-4f9b-9f3c-8d9c2f5a6b71")


def test_builder_emits_only_the_v1_allowlist() -> None:
    report = build_core_metadata_report(
        "2026.12.0",
        "0.1.0",
        generated_at=datetime(2026, 12, 28, 20, 0, tzinfo=timezone.utc),
        report_id=FIXED_ID,
    )

    assert report == {
        "schema_id": "urn:github:kraroed:home-assistant-github-reporter:report:1",
        "schema_version": 1,
        "report_id": str(FIXED_ID),
        "generated_at": "2026-12-28T20:00:00Z",
        "home_assistant": {"core_version": "2026.12.0"},
        "reporter": {"integration_version": "0.1.0"},
        "source_coverage": [{"source_id": "core_metadata", "status": "collected"}],
        "omissions": [],
    }


def test_builder_normalizes_aware_timestamp_to_utc() -> None:
    report = build_core_metadata_report(
        "2026.12.0",
        "0.1.0",
        generated_at=datetime(
            2026, 12, 28, 21, 0, tzinfo=timezone(timedelta(hours=1))
        ),
        report_id=FIXED_ID,
    )
    assert report["generated_at"] == "2026-12-28T20:00:00Z"


def test_builder_rejects_naive_timestamp() -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        build_core_metadata_report(
            "2026.12.0",
            "0.1.0",
            generated_at=datetime(2026, 12, 28, 20, 0),
        )


def test_builder_rejects_non_v4_report_id() -> None:
    with pytest.raises(ValueError, match="UUIDv4"):
        build_core_metadata_report(
            "2026.12.0",
            "0.1.0",
            report_id=UUID("8d3f8c2e-1e44-1f9b-9f3c-8d9c2f5a6b71"),
        )


@pytest.mark.parametrize(
    ("core_version", "integration_version"),
    [
        ("has spaces", "0.1.0"),
        ("2026.12.0", "../path"),
        ("x" * 65, "0.1.0"),
        ("2026.12.0", "secret\\nvalue"),
    ],
)
def test_builder_validates_versions_before_returning(
    core_version: str, integration_version: str
) -> None:
    with pytest.raises(ReportValidationError):
        build_core_metadata_report(core_version, integration_version)


def test_builder_generates_fresh_uuidv4_by_default() -> None:
    first = build_core_metadata_report("2026.12.0", "0.1.0")
    second = build_core_metadata_report("2026.12.0", "0.1.0")

    assert UUID(first["report_id"]).version == 4
    assert UUID(second["report_id"]).version == 4
    assert first["report_id"] != second["report_id"]
