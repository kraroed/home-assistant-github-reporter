"""Home Assistant runtime adapters for allowlisted report metadata."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from homeassistant.const import __version__ as CORE_VERSION
from homeassistant.core import HomeAssistant
from homeassistant.loader import async_get_integration

from .const import DOMAIN
from .entity_health import async_collect_entity_health
from .report import ReportV1
from .report_builder import build_core_metadata_report
from .report_builder_v2 import build_report_v2


async def _integration_version(hass: HomeAssistant) -> str:
    integration = await async_get_integration(hass, DOMAIN)
    version = str(integration.version) if integration.version is not None else None
    if not isinstance(version, str) or not version:
        raise ValueError("Integration manifest must declare a version string")
    return version


async def async_build_core_metadata_report(
    hass: HomeAssistant,
    *,
    generated_at: datetime | None = None,
    report_id: UUID | None = None,
) -> ReportV1:
    """Retain the v1 builder adapter for compatibility and regression tests."""
    return build_core_metadata_report(
        CORE_VERSION,
        await _integration_version(hass),
        generated_at=generated_at,
        report_id=report_id,
    )


async def async_build_report(
    hass: HomeAssistant,
    *,
    include_entity_health_summary: bool = False,
    generated_at: datetime | None = None,
    report_id: UUID | None = None,
) -> dict[str, object]:
    """Build a v2 report; collect states only for an explicit true opt-in."""
    if type(include_entity_health_summary) is not bool:
        raise TypeError("include_entity_health_summary must be a boolean")

    integration_version = await _integration_version(hass)
    outcome = (
        await async_collect_entity_health(hass)
        if include_entity_health_summary
        else None
    )
    return build_report_v2(
        CORE_VERSION,
        integration_version,
        entity_health=outcome,
        generated_at=generated_at,
        report_id=report_id,
    )
