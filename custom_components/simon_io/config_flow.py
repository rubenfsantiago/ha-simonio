"""Config flow for Simon iO Local."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.config_entries import ConfigFlowResult, OptionsFlowWithReload
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import (
    SimonIOAuthenticationError,
    SimonIOClient,
    SimonIOConnectionError,
)
from .const import (
    CONF_CREDENTIAL,
    CONF_DEVICE_IDS,
    CONF_SCAN_INTERVAL,
    DEFAULT_PORT,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
    parse_device_ids,
)


def _schema(defaults: dict[str, Any] | None = None) -> vol.Schema:
    defaults = defaults or {}
    return vol.Schema(
        {
            vol.Required(
                CONF_HOST, default=defaults.get(CONF_HOST, "simonhubpro.local")
            ): str,
            vol.Required(
                CONF_PORT, default=defaults.get(CONF_PORT, DEFAULT_PORT)
            ): vol.All(vol.Coerce(int), vol.Range(min=1, max=65535)),
            vol.Required(
                CONF_CREDENTIAL, default=defaults.get(CONF_CREDENTIAL, "")
            ): TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD)),
            vol.Required(
                CONF_DEVICE_IDS, default=defaults.get(CONF_DEVICE_IDS, "")
            ): str,
            vol.Required(
                CONF_SCAN_INTERVAL,
                default=defaults.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
            ): vol.All(
                vol.Coerce(int),
                vol.Range(min=MIN_SCAN_INTERVAL, max=MAX_SCAN_INTERVAL),
            ),
        }
    )


async def _validate_input(hass: HomeAssistant, data: dict[str, Any]) -> None:
    device_ids = parse_device_ids(data[CONF_DEVICE_IDS])
    if not device_ids:
        raise ValueError("At least one device ID is required")
    client = SimonIOClient(
        async_get_clientsession(hass),
        data[CONF_HOST],
        data[CONF_PORT],
        data[CONF_CREDENTIAL],
    )
    await client.async_validate()
    await client.async_get_devices(device_ids)


class SimonIOConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Simon iO Local."""

    VERSION = 1
    _reauth_entry: config_entries.ConfigEntry

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Set up Simon iO Local from the UI."""
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                await _validate_input(self.hass, user_input)
            except SimonIOAuthenticationError:
                errors["base"] = "invalid_auth"
            except SimonIOConnectionError:
                errors["base"] = "cannot_connect"
            except ValueError:
                errors[CONF_DEVICE_IDS] = "device_ids_required"
            else:
                unique_id = f"{user_input[CONF_HOST]}:{user_input[CONF_PORT]}"
                await self.async_set_unique_id(unique_id.lower())
                self._abort_if_unique_id_configured()
                user_input[CONF_DEVICE_IDS] = ",".join(
                    parse_device_ids(user_input[CONF_DEVICE_IDS])
                )
                return self.async_create_entry(
                    title=f"Simon iO Local ({user_input[CONF_HOST]})",
                    data=user_input,
                )

        return self.async_show_form(
            step_id="user",
            data_schema=_schema(user_input),
            errors=errors,
        )

    async def async_step_reauth(self, entry_data: dict[str, Any]) -> ConfigFlowResult:
        """Start reauthentication after the hub rejects the credential."""
        self._reauth_entry = self._get_reauth_entry()
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Update a rejected Basic credential."""
        errors: dict[str, str] = {}
        if user_input is not None:
            data = {**self._reauth_entry.data, **user_input}
            try:
                await _validate_input(self.hass, data)
            except SimonIOAuthenticationError:
                errors["base"] = "invalid_auth"
            except SimonIOConnectionError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_update_reload_and_abort(
                    self._reauth_entry,
                    data_updates={CONF_CREDENTIAL: user_input[CONF_CREDENTIAL]},
                )
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_CREDENTIAL): TextSelector(
                        TextSelectorConfig(type=TextSelectorType.PASSWORD)
                    )
                }
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> SimonIOOptionsFlow:
        """Return the options flow."""
        return SimonIOOptionsFlow()


class SimonIOOptionsFlow(OptionsFlowWithReload):
    """Configure device IDs and polling interval."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage Simon iO options."""
        errors: dict[str, str] = {}
        if user_input is not None:
            device_ids = parse_device_ids(user_input[CONF_DEVICE_IDS])
            if device_ids:
                user_input[CONF_DEVICE_IDS] = ",".join(device_ids)
                return self.async_create_entry(data=user_input)
            errors[CONF_DEVICE_IDS] = "device_ids_required"

        defaults = {
            CONF_DEVICE_IDS: self.config_entry.options.get(
                CONF_DEVICE_IDS, self.config_entry.data[CONF_DEVICE_IDS]
            ),
            CONF_SCAN_INTERVAL: self.config_entry.options.get(
                CONF_SCAN_INTERVAL,
                self.config_entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
            ),
        }
        schema = vol.Schema(
            {
                vol.Required(CONF_DEVICE_IDS, default=defaults[CONF_DEVICE_IDS]): str,
                vol.Required(
                    CONF_SCAN_INTERVAL,
                    default=defaults[CONF_SCAN_INTERVAL],
                ): vol.All(
                    vol.Coerce(int),
                    vol.Range(min=MIN_SCAN_INTERVAL, max=MAX_SCAN_INTERVAL),
                ),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)
