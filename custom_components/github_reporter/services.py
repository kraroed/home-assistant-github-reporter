"""Explicit report generation and manual GitHub upload services."""

from __future__ import annotations

import json

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse
from homeassistant.exceptions import HomeAssistantError, Unauthorized
from homeassistant.helpers import selector
from homeassistant.helpers.service import async_register_admin_service

from .const import DOMAIN, SERVICE_GENERATE_REPORT, SERVICE_UPLOAD_REPORT
from .github_upload import UploadError, async_upload_report
from .metadata import async_build_report
from .report import serialize_report


def _strict_boolean(value: object) -> bool:
    """Validate an actual bool without coercion (including bool/int lookalikes)."""
    if type(value) is not bool:
        raise vol.Invalid("include_entity_health_summary must be a boolean")
    return value


async def _async_generate_report(call: ServiceCall) -> dict[str, object]:
    """Build and return one validated, bounded report when explicitly called."""
    try:
        report = await async_build_report(
            call.hass,
            include_entity_health_summary=call.data["include_entity_health_summary"],
        )
        return json.loads(serialize_report(report))
    except Exception as err:
        raise HomeAssistantError("Unable to generate a valid report") from err


async def _async_upload_report(call: ServiceCall) -> dict[str, str]:
    """Upload only the report supplied by an authenticated administrator."""
    if not call.context.user_id:
        raise Unauthorized(context=call.context)

    entry = call.hass.config_entries.async_get_entry(call.data["config_entry"])
    if not isinstance(entry, ConfigEntry):
        raise UploadError("Selected report destination is not available")

    try:
        return await async_upload_report(call.hass, entry, call.data["report"])
    except UploadError:
        raise
    except Exception as err:
        raise HomeAssistantError("Unable to upload the supplied report") from err


def async_register_services(hass: HomeAssistant) -> None:
    """Register domain-level services once an entry is loaded."""
    async_register_admin_service(
        hass,
        DOMAIN,
        SERVICE_GENERATE_REPORT,
        _async_generate_report,
        schema=vol.Schema(
            {
                vol.Optional("include_entity_health_summary", default=False): _strict_boolean
            },
            extra=vol.PREVENT_EXTRA,
        ),
        supports_response=SupportsResponse.ONLY,
    )
    async_register_admin_service(
        hass,
        DOMAIN,
        SERVICE_UPLOAD_REPORT,
        _async_upload_report,
        schema=vol.Schema(
            {
                vol.Required("config_entry"): selector.ConfigEntrySelector(
                    selector.ConfigEntrySelectorConfig(integration=DOMAIN)
                ),
                vol.Required("report"): selector.ObjectSelector(
                    selector.ObjectSelectorConfig()
                ),
            },
            extra=vol.PREVENT_EXTRA,
        ),
        supports_response=SupportsResponse.ONLY,
    )


def async_unregister_services(hass: HomeAssistant) -> None:
    """Remove domain-level services after the final entry unloads."""
    hass.services.async_remove(DOMAIN, SERVICE_GENERATE_REPORT)
    hass.services.async_remove(DOMAIN, SERVICE_UPLOAD_REPORT)
