"""Tests for the Home Assistant Core metadata runtime adapter."""

from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import UUID

import pytest

from custom_components.github_reporter import metadata


FIXED_ID = UUID("8d3f8c2e-1e44-4f9b-9f3c-8d9c2f5a6b71")


@pytest.mark.asyncio
async def test_adapter_uses_core_and_loaded_integration_versions(
    hass, monkeypatch: pytest.MonkeyPatch
) -> None:
    integration = SimpleNamespace(version="0.1.0")
    get_integration = AsyncMock(return_value=integration)
    monkeypatch.setattr(metadata, "async_get_integration", get_integration)
    monkeypatch.setattr(metadata, "CORE_VERSION", "2026.12.0")

    report = await metadata.async_build_core_metadata_report(
        hass,
        generated_at=datetime(2026, 12, 28, 20, 0, tzinfo=timezone.utc),
        report_id=FIXED_ID,
    )

    get_integration.assert_awaited_once_with(hass, "github_reporter")
    assert report["home_assistant"] == {"core_version": "2026.12.0"}
    assert report["reporter"] == {"integration_version": "0.1.0"}
    assert set(report) == {
        "schema_id",
        "schema_version",
        "report_id",
        "generated_at",
        "home_assistant",
        "reporter",
        "source_coverage",
        "omissions",
    }


@pytest.mark.asyncio
async def test_adapter_rejects_missing_manifest_version(
    hass, monkeypatch: pytest.MonkeyPatch
) -> None:
    get_integration = AsyncMock(return_value=SimpleNamespace(version=None))
    monkeypatch.setattr(metadata, "async_get_integration", get_integration)

    with pytest.raises(ValueError, match="version string"):
        await metadata.async_build_core_metadata_report(hass)


@pytest.mark.asyncio
async def test_adapter_does_not_swallow_integration_lookup_failure(
    hass, monkeypatch: pytest.MonkeyPatch
) -> None:
    get_integration = AsyncMock(side_effect=RuntimeError("loader failure"))
    monkeypatch.setattr(metadata, "async_get_integration", get_integration)

    with pytest.raises(RuntimeError, match="loader failure"):
        await metadata.async_build_core_metadata_report(hass)
