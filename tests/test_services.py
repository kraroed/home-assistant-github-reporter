"""Tests for the explicit local-only report generation service."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest
import voluptuous as vol

from homeassistant.core import Context
from homeassistant.exceptions import HomeAssistantError, ServiceNotFound, Unauthorized
from pytest_homeassistant.common import MockConfigEntry

from custom_components.github_reporter.const import (
    DOMAIN,
    SERVICE_GENERATE_REPORT,
    SERVICE_UPLOAD_REPORT,
)
from custom_components.github_reporter.report import validate_report


def _entry() -> MockConfigEntry:
    """Create a config entry with destination data the service must not read."""
    return MockConfigEntry(
        domain=DOMAIN,
        data={"owner": "private-owner", "repository": "private-repo", "token": "secret"},
        title="private-owner/private-repo",
        entry_id=str(uuid4()),
    )


@pytest.mark.asyncio
async def test_setup_registers_service_without_generating_report(hass) -> None:
    entry = _entry()
    entry.add_to_hass(hass)

    with patch(
        "custom_components.github_reporter.services.async_build_report",
        new_callable=AsyncMock,
    ) as build:
        assert await hass.config_entries.async_setup(entry.entry_id)

    assert hass.services.has_service(DOMAIN, SERVICE_GENERATE_REPORT)
    assert hass.services.has_service(DOMAIN, SERVICE_UPLOAD_REPORT)
    build.assert_not_awaited()


@pytest.mark.asyncio
async def test_service_returns_valid_json_native_report(hass) -> None:
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)

    response = await hass.services.async_call(
        DOMAIN, SERVICE_GENERATE_REPORT, {}, blocking=True, return_response=True
    )

    validate_report(response)
    assert response["schema_version"] == 2
    assert response["source_coverage"][1]["status"] == "disabled"
    assert set(response) == {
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
async def test_each_invocation_returns_a_fresh_report(hass) -> None:
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)

    first = await hass.services.async_call(
        DOMAIN, SERVICE_GENERATE_REPORT, {}, blocking=True, return_response=True
    )
    second = await hass.services.async_call(
        DOMAIN, SERVICE_GENERATE_REPORT, {}, blocking=True, return_response=True
    )

    assert first["report_id"] != second["report_id"]


@pytest.mark.asyncio
async def test_service_rejects_extra_fields(hass) -> None:
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)

    with pytest.raises(vol.Invalid):
        await hass.services.async_call(
            DOMAIN,
            SERVICE_GENERATE_REPORT,
            {"unexpected": "must not be accepted"},
            blocking=True,
            return_response=True,
        )


@pytest.mark.asyncio
async def test_service_requires_admin_for_user_context(hass, hass_read_only_user) -> None:
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)

    with pytest.raises(Unauthorized):
        await hass.services.async_call(
            DOMAIN,
            SERVICE_GENERATE_REPORT,
            {},
            blocking=True,
            return_response=True,
            context=Context(user_id=hass_read_only_user.id),
        )


@pytest.mark.asyncio
async def test_service_wraps_adapter_errors_without_leaking_details(hass) -> None:
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)

    with (
        patch(
            "custom_components.github_reporter.services.async_build_report",
            new_callable=AsyncMock,
            side_effect=RuntimeError("sensitive loader detail"),
        ),
        pytest.raises(HomeAssistantError, match="Unable to generate a valid report"),
    ):
        await hass.services.async_call(
            DOMAIN, SERVICE_GENERATE_REPORT, {}, blocking=True, return_response=True
        )


@pytest.mark.asyncio
async def test_service_wraps_serializer_errors(hass) -> None:
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)

    with (
        patch(
            "custom_components.github_reporter.services.serialize_report",
            side_effect=ValueError("internal validation detail"),
        ),
        pytest.raises(HomeAssistantError, match="Unable to generate a valid report"),
    ):
        await hass.services.async_call(
            DOMAIN, SERVICE_GENERATE_REPORT, {}, blocking=True, return_response=True
        )


@pytest.mark.asyncio
async def test_service_does_not_read_config_entries_or_destination_data(hass) -> None:
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)

    with (
        patch.object(
            hass.config_entries,
            "async_entries",
            side_effect=AssertionError("service must not enumerate config entries"),
        ),
        patch.object(
            hass.config_entries,
            "async_loaded_entries",
            side_effect=AssertionError("service must not enumerate loaded entries"),
        ),
    ):
        response = await hass.services.async_call(
            DOMAIN, SERVICE_GENERATE_REPORT, {}, blocking=True, return_response=True
        )

    validate_report(response)


@pytest.mark.asyncio
async def test_service_stays_registered_until_last_entry_unloads(hass) -> None:
    first = _entry()
    first.add_to_hass(hass)

    # Setting up the first entry initializes the integration domain and can
    # also load entries that were already added to Home Assistant. Add the
    # second entry only after the first setup to exercise the later-entry path.
    assert await hass.config_entries.async_setup(first.entry_id)

    second = _entry()
    second.add_to_hass(hass)
    assert await hass.config_entries.async_setup(second.entry_id)
    assert hass.services.has_service(DOMAIN, SERVICE_GENERATE_REPORT)

    assert await hass.config_entries.async_unload(first.entry_id)
    assert hass.services.has_service(DOMAIN, SERVICE_GENERATE_REPORT)

    assert await hass.config_entries.async_unload(second.entry_id)
    assert not hass.services.has_service(DOMAIN, SERVICE_GENERATE_REPORT)
    assert not hass.services.has_service(DOMAIN, SERVICE_UPLOAD_REPORT)

    with pytest.raises(ServiceNotFound):
        await hass.services.async_call(
            DOMAIN, SERVICE_GENERATE_REPORT, {}, blocking=True, return_response=True
        )


@pytest.mark.asyncio
@pytest.mark.parametrize("value", ["true", 1, None])
async def test_service_rejects_non_boolean_entity_health_opt_in(hass, value) -> None:
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    with pytest.raises(vol.Invalid):
        await hass.services.async_call(
            DOMAIN, SERVICE_GENERATE_REPORT,
            {"include_entity_health_summary": value},
            blocking=True, return_response=True,
        )
