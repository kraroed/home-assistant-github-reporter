"""Config and options flows for Home Assistant GitHub Reporter."""

from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import (
    CONF_BRANCH,
    CONF_OWNER,
    CONF_REPORT_DIRECTORY,
    CONF_REPOSITORY,
    CONF_TOKEN,
    DEFAULT_BRANCH,
    DEFAULT_REPORT_DIRECTORY,
    DOMAIN,
)
from .github import (
    GitHubAuthenticationError,
    GitHubConnectionError,
    GitHubPermissionError,
    GitHubPublicRepositoryError,
    GitHubRepositoryNotFoundError,
    async_validate_repository,
    is_valid_branch,
    is_valid_owner,
    is_valid_report_directory,
    is_valid_repository,
)


class GitHubReporterConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up one private GitHub repository destination."""

    VERSION = 1

    async def async_step_user(self, user_input: dict | None = None):
        """Collect credentials and validate repository access."""
        errors: dict[str, str] = {}
        if user_input is not None:
            owner = user_input[CONF_OWNER].strip()
            repository = user_input[CONF_REPOSITORY].strip()
            token = user_input[CONF_TOKEN].strip()

            if (
                not is_valid_owner(owner)
                or not is_valid_repository(repository)
                or not token
                or len(token) > 512
            ):
                errors["base"] = "invalid_repository"
            else:
                try:
                    await async_validate_repository(
                        async_get_clientsession(self.hass), owner, repository, token
                    )
                except GitHubAuthenticationError:
                    errors["base"] = "invalid_auth"
                except GitHubRepositoryNotFoundError:
                    errors["base"] = "repository_not_found"
                except GitHubPermissionError:
                    errors["base"] = "insufficient_permissions"
                except GitHubPublicRepositoryError:
                    errors["base"] = "private_repository_required"
                except GitHubConnectionError:
                    errors["base"] = "cannot_connect"
                else:
                    await self.async_set_unique_id(f"{owner}/{repository}".casefold())
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(
                        title=f"{owner}/{repository}",
                        data={
                            CONF_OWNER: owner,
                            CONF_REPOSITORY: repository,
                            CONF_TOKEN: token,
                        },
                    )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_OWNER): str,
                    vol.Required(CONF_REPOSITORY): str,
                    vol.Required(CONF_TOKEN): selector.TextSelector(
                        selector.TextSelectorConfig(
                            type=selector.TextSelectorType.PASSWORD
                        )
                    ),
                }
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Return the options flow for this destination."""
        return GitHubReporterOptionsFlow()


class GitHubReporterOptionsFlow(OptionsFlow):
    """Manage non-secret destination preferences."""

    async def async_step_init(self, user_input: dict | None = None):
        """Set the report branch and dedicated report directory."""
        if user_input is not None:
            if not is_valid_branch(user_input[CONF_BRANCH]):
                return self.async_show_form(
                    step_id="init",
                    data_schema=self._options_schema(),
                    errors={"base": "invalid_branch"},
                )
            if not is_valid_report_directory(user_input[CONF_REPORT_DIRECTORY]):
                return self.async_show_form(
                    step_id="init",
                    data_schema=self._options_schema(),
                    errors={"base": "invalid_report_directory"},
                )
            return self.async_create_entry(title="", data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=self._options_schema(),
        )

    def _options_schema(self) -> vol.Schema:
        """Return the destination-preference schema."""
        return vol.Schema(
            {
                vol.Required(
                    CONF_BRANCH,
                    default=self.config_entry.options.get(CONF_BRANCH, DEFAULT_BRANCH),
                ): str,
                vol.Required(
                    CONF_REPORT_DIRECTORY,
                    default=self.config_entry.options.get(
                        CONF_REPORT_DIRECTORY, DEFAULT_REPORT_DIRECTORY
                    ),
                ): str,
            }
        )
