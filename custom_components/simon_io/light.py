"""Light entities for Simon iO on/off devices."""

from __future__ import annotations

from typing import Any

from homeassistant.components.light import ColorMode, LightEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import SimonIOConfigEntry
from .coordinator import SimonIOCoordinator
from .entity import SimonIOEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SimonIOConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up lights for devices with a switch state."""
    coordinator = entry.runtime_data
    async_add_entities(
        SimonIOLight(coordinator, device_id)
        for device_id, device in coordinator.data.items()
        if "switch" in device and "default" in device["switch"]
    )


class SimonIOLight(SimonIOEntity, LightEntity):
    """Represent a Simon iO on/off device as a light."""

    _attr_color_mode = ColorMode.ONOFF
    _attr_supported_color_modes = {ColorMode.ONOFF}

    def __init__(self, coordinator: SimonIOCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id)
        self._attr_unique_id = f"{device_id}_light"
        self._attr_name = None

    @property
    def is_on(self) -> bool | None:
        """Return the current on/off state."""
        return self.device.get("switch", {}).get("default", {}).get("state")

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the device on."""
        device = await self.coordinator.client.async_set_switch(self.device_id, True)
        self.coordinator.async_update_device(device)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the device off."""
        device = await self.coordinator.client.async_set_switch(self.device_id, False)
        self.coordinator.async_update_device(device)
