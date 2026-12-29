"""Explicit, local-only report generation service."""

from __future__ import annotations

import json

import voluptuous as vol

from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.service import async_register_admin_service

from .const import DOMAIN, SERVICE_GENERATE_REPORT
from .metadata import async_build_core_metadata_report
from .report import serialize_report


async def _async_generate_report(call: ServiceCall) -> dict[str, object]:
    """Build and return one validated, bounded report when explicitly called."""
    try:
        report = await async_build_core_metadata_report(call.hass)
        # Serialization applies the shared strict validator and byte ceiling.
        # Decode the canonical JSON to return only JSON-native response values.
        return json.loads(serialize_report(report))
    except Exception as err:
        # Never expose provider/loader details or report contents in service errors.
        raise HomeAssistantError("Unable to generate a valid report") from err


def async_register_services(hass: HomeAssistant) -> None:
    """Register the domain-level report service once an entry is loaded."""
    async_register_admin_service(
        hass,
        DOMAIN,
        SERVICE_GENERATE_REPORT,
        _async_generate_report,
        schema=vol.Schema({}, extra=vol.PREVENT_EXTRA),
        supports_response=SupportsResponse.ONLY,
    )


def async_unregister_services(hass: HomeAssistant) -> None:
    """Remove the domain-level report service after the final entry unloads."""
    hass.services.async_remove(DOMAIN, SERVICE_GENERATE_REPORT)
