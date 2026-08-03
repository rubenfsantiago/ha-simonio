"""Data coordinator for Simon iO Local."""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import (
    SimonIOAuthenticationError,
    SimonIOClient,
    SimonIOConnectionError,
)
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class SimonIOCoordinator(DataUpdateCoordinator[dict[str, dict[str, Any]]]):
    """Coordinate efficient polling of configured Simon iO devices."""

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        client: SimonIOClient,
        scan_interval: int,
    ) -> None:
        super().__init__(
            hass,
            logger=_LOGGER,
            config_entry=config_entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=scan_interval),
        )
        self.client = client

    async def _async_update_data(self) -> dict[str, dict[str, Any]]:
        """Fetch the complete local device inventory in one request."""
        try:
            return await self.client.async_get_devices()
        except SimonIOAuthenticationError as err:
            raise ConfigEntryAuthFailed from err
        except SimonIOConnectionError as err:
            raise UpdateFailed(str(err)) from err

    def async_update_device(self, device: dict[str, Any]) -> None:
        """Apply a command response immediately to coordinator memory."""
        data = dict(self.data or {})
        data[device["id"]] = device
        self.async_set_updated_data(data)
