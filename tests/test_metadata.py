"""Tests for the Home Assistant report runtime adapters."""

from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import UUID

import pytest

from custom_components.github_reporter import metadata
from custom_components.github_reporter.entity_health import EntityHealthSuccess, EntityHealthCounts

FIXED_ID = UUID("8d3f8c2e-1e44-4f9b-9f3c-8d9c2f5a6b71")


@pytest.mark.asyncio
async def test_v1_compatibility_adapter_still_builds_v1(hass, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(metadata, "async_get_integration", AsyncMock(return_value=SimpleNamespace(version="0.1.0")))
    monkeypatch.setattr(metadata, "CORE_VERSION", "2026.12.0")
    report = await metadata.async_build_core_metadata_report(
        hass, generated_at=datetime(2026, 12, 28, 20, 0, tzinfo=timezone.utc), report_id=FIXED_ID
    )
    assert report["schema_version"] == 1


@pytest.mark.asyncio
async def test_v2_adapter_defaults_to_disabled_and_never_touches_state_machine(hass, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(metadata, "async_get_integration", AsyncMock(return_value=SimpleNamespace(version="0.1.0")))
    monkeypatch.setattr(metadata, "CORE_VERSION", "2026.12.0")
    fake_hass = SimpleNamespace(states=SimpleNamespace(
        async_entity_ids_count=lambda: (_ for _ in ()).throw(AssertionError("must not preflight")),
        async_all=lambda: (_ for _ in ()).throw(AssertionError("must not enumerate")),
    ))
    report = await metadata.async_build_report(fake_hass)
    assert report["schema_version"] == 2
    assert report["source_coverage"][1]["status"] == "disabled"


@pytest.mark.asyncio
async def test_v2_adapter_collects_only_when_explicitly_enabled(hass, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(metadata, "async_get_integration", AsyncMock(return_value=SimpleNamespace(version="0.1.0")))
    monkeypatch.setattr(metadata, "CORE_VERSION", "2026.12.0")
    monkeypatch.setattr(metadata, "async_collect_entity_health", AsyncMock(return_value=EntityHealthSuccess(EntityHealthCounts(0, 0, 0, 0))))
    report = await metadata.async_build_report(hass, include_entity_health_summary=True)
    assert report["source_coverage"][1]["status"] == "collected"
    metadata.async_collect_entity_health.assert_awaited_once_with(hass)


@pytest.mark.asyncio
async def test_v2_adapter_rejects_non_boolean_opt_in(hass) -> None:
    with pytest.raises(TypeError):
        await metadata.async_build_report(hass, include_entity_health_summary=1)
