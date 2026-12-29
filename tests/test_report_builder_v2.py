"""Tests for schema-v2 report construction from typed outcomes."""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

import pytest

from custom_components.github_reporter.entity_health import (
    EntityHealthCounts,
    EntityHealthRecordLimit,
    EntityHealthSourceError,
    EntityHealthSuccess,
)
from custom_components.github_reporter.report import validate_report
from custom_components.github_reporter.report_builder_v2 import build_report_v2

FIXED_ID = UUID("8d3f8c2e-1e44-4f9b-9f3c-8d9c2f5a6b71")
FIXED_TIME = datetime(2026, 12, 28, 20, 0, tzinfo=timezone.utc)


def test_builder_emits_v2_disabled_by_default() -> None:
    report = build_report_v2("2026.12.0", "0.1.0", generated_at=FIXED_TIME, report_id=FIXED_ID)
    validate_report(report)
    assert report["schema_version"] == 2
    assert report["source_coverage"][1]["status"] == "disabled"
    assert "entity_health_summary" not in report
    assert report["omissions"] == []


def test_builder_maps_success_counts_without_extra_data() -> None:
    outcome = EntityHealthSuccess(EntityHealthCounts(3, 1, 1, 1))
    report = build_report_v2("2026.12.0", "0.1.0", entity_health=outcome, generated_at=FIXED_TIME, report_id=FIXED_ID)
    validate_report(report)
    assert report["entity_health_summary"] == {
        "total_entities": 3,
        "unavailable_entities": 1,
        "unknown_entities": 1,
        "other_entities": 1,
    }


@pytest.mark.parametrize(("outcome", "reason"), [
    (EntityHealthRecordLimit(), "record_limit"),
    (EntityHealthSourceError(), "source_error"),
])
def test_builder_preserves_typed_failure_reason(outcome, reason) -> None:
    report = build_report_v2("2026.12.0", "0.1.0", entity_health=outcome, generated_at=FIXED_TIME, report_id=FIXED_ID)
    validate_report(report)
    assert report["source_coverage"][1]["status"] == "failed"
    assert report["omissions"] == [
        {"source_id": "entity_health_summary", "reason": reason, "count": 1}
    ]


def test_builder_rejects_unrecognized_outcome() -> None:
    with pytest.raises(TypeError):
        build_report_v2("2026.12.0", "0.1.0", entity_health=object())
