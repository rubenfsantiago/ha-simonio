"""Simon iO Local integration."""

from __future__ import annotations

from base64 import b64encode

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_PORT, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import SimonIOClient
from .const import (
    CONF_CREDENTIAL,
    CONF_DEVICE_IDS,
    CONF_SCAN_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    PLATFORMS,
)
from .coordinator import SimonIOCoordinator

type SimonIOConfigEntry = ConfigEntry[SimonIOCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: SimonIOConfigEntry) -> bool:
    """Set up Simon iO Local from a config entry."""
    client = SimonIOClient(
        async_get_clientsession(hass),
        entry.data[CONF_HOST],
        entry.data[CONF_PORT],
        entry.data[CONF_CREDENTIAL],
    )
    scan_interval = entry.options.get(
        CONF_SCAN_INTERVAL,
        entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
    )
    coordinator = SimonIOCoordinator(hass, entry, client, int(scan_interval))

    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: SimonIOConfigEntry) -> bool:
    """Unload a Simon iO Local config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Migrate legacy manual-discovery and username/password entries."""
    if entry.version != 1:
        return False

    if entry.minor_version < 2:
        data = dict(entry.data)
        options = dict(entry.options)

        if CONF_CREDENTIAL not in data:
            username = data.get(CONF_USERNAME)
            password = data.get(CONF_PASSWORD)
            if not isinstance(username, str) or not isinstance(password, str):
                return False
            login = f"{username}:{password}".encode()
            data[CONF_CREDENTIAL] = b64encode(login).decode()

        data.pop(CONF_USERNAME, None)
        data.pop(CONF_PASSWORD, None)
        data.pop(CONF_DEVICE_IDS, None)
        options.pop(CONF_DEVICE_IDS, None)
        hass.config_entries.async_update_entry(
            entry,
            data=data,
            options=options,
            version=1,
            minor_version=2,
        )

    return True
