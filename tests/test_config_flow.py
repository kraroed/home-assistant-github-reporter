"""Config-flow and startup safety tests."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from homeassistant.config_entries import SOURCE_USER
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.github_reporter.const import (
    CONF_OWNER,
    CONF_REPOSITORY,
    CONF_TOKEN,
    DOMAIN,
)


@pytest.mark.asyncio
async def test_config_flow_validates_before_creating_entry(hass, enable_custom_integrations) -> None:
    with patch(
        "custom_components.github_reporter.config_flow.async_validate_repository"
    ) as validate:
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": SOURCE_USER}
        )
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={
                CONF_OWNER: "sample-owner",
                CONF_REPOSITORY: "private-reports",
                CONF_TOKEN: "test-token",
            },
        )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "sample-owner/private-reports"
    assert result["data"][CONF_TOKEN] == "test-token"
    validate.assert_awaited_once()


@pytest.mark.asyncio
async def test_options_flow_stores_non_secret_preferences(hass, enable_custom_integrations) -> None:
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_OWNER: "sample-owner",
            CONF_REPOSITORY: "private-reports",
            CONF_TOKEN: "secret",
        },
        title="sample-owner/private-reports",
        source=SOURCE_USER,
    )
    entry.add_to_hass(hass)

    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        user_input={
            "branch": "main",
            "report_directory": "home-assistant-reports",
        },
    )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"]["branch"] == "main"
    assert result["data"]["report_directory"] == "home-assistant-reports"


@pytest.mark.asyncio
async def test_setup_entry_does_not_contact_github(hass, enable_custom_integrations) -> None:
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_OWNER: "sample-owner",
            CONF_REPOSITORY: "private-reports",
            CONF_TOKEN: "secret",
        },
        title="sample-owner/private-reports",
        source=SOURCE_USER,
    )
    entry.add_to_hass(hass)

    with patch(
        "custom_components.github_reporter.config_flow.async_validate_repository"
    ) as validate:
        assert await hass.config_entries.async_setup(entry.entry_id)
        validate.assert_not_awaited()

@pytest.mark.asyncio
async def test_config_flow_rejects_empty_token_without_request(hass, enable_custom_integrations) -> None:
    with patch(
        "custom_components.github_reporter.config_flow.async_validate_repository"
    ) as validate:
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": SOURCE_USER}
        )
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={
                CONF_OWNER: "sample-owner",
                CONF_REPOSITORY: "private-reports",
                CONF_TOKEN: "",
            },
        )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"]["base"] == "invalid_token"
    validate.assert_not_awaited()
