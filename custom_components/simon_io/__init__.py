"""Simon iO Local integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import SimonIOClient
from .const import (
    CONF_CREDENTIAL,
    CONF_DEVICE_IDS,
    CONF_SCAN_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    PLATFORMS,
    parse_device_ids,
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
    device_ids = parse_device_ids(
        entry.options.get(CONF_DEVICE_IDS, entry.data[CONF_DEVICE_IDS])
    )
    scan_interval = entry.options.get(
        CONF_SCAN_INTERVAL,
        entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
    )
    coordinator = SimonIOCoordinator(
        hass, entry, client, device_ids, int(scan_interval)
    )

    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: SimonIOConfigEntry) -> bool:
    """Unload a Simon iO Local config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
