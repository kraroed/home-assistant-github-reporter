"""Home Assistant runtime adapter for the allowlisted Core metadata report."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from homeassistant.const import __version__ as CORE_VERSION
from homeassistant.core import HomeAssistant
from homeassistant.loader import async_get_integration

from .const import DOMAIN
from .report import ReportV1
from .report_builder import build_core_metadata_report


async def async_build_core_metadata_report(
    hass: HomeAssistant,
    *,
    generated_at: datetime | None = None,
    report_id: UUID | None = None,
) -> ReportV1:
    """Read only the two approved version scalars and build a validated report.

    This adapter performs no network requests, config-entry reads, collection,
    scheduling, or writes. It is intentionally not called during integration
    setup. The integration version comes from Home Assistant's loaded
    Integration metadata, rather than a separately hard-coded version.
    """
    integration = await async_get_integration(hass, DOMAIN)
    # Home Assistant exposes this manifest version as AwesomeVersion, not a
    # built-in str. Convert the trusted scalar explicitly for schema v1.
    integration_version = str(integration.version) if integration.version is not None else None
    if not isinstance(integration_version, str) or not integration_version:
        raise ValueError("Integration manifest must declare a version string")

    return build_core_metadata_report(
        CORE_VERSION,
        integration_version,
        generated_at=generated_at,
        report_id=report_id,
    )
