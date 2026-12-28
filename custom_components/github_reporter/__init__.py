"""Home Assistant GitHub Reporter integration."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN
from .services import async_register_services, async_unregister_services

_LOADED_ENTRY_IDS = "loaded_entry_ids"


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Load a destination and register one domain-level local report service."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    loaded_entry_ids = domain_data.setdefault(_LOADED_ENTRY_IDS, set())

    if not loaded_entry_ids:
        async_register_services(hass)

    loaded_entry_ids.add(entry.entry_id)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unregister the service only after the final config entry unloads."""
    domain_data = hass.data.get(DOMAIN)
    if not domain_data:
        return True

    loaded_entry_ids = domain_data.get(_LOADED_ENTRY_IDS)
    if loaded_entry_ids is None or entry.entry_id not in loaded_entry_ids:
        return True

    loaded_entry_ids.remove(entry.entry_id)
    if not loaded_entry_ids:
        async_unregister_services(hass)
        domain_data.pop(_LOADED_ENTRY_IDS)
        if not domain_data:
            hass.data.pop(DOMAIN)

    return True
