"""Cover entities for Simon iO blinds."""

from __future__ import annotations

from typing import Any

from homeassistant.components.cover import (
    ATTR_POSITION,
    CoverDeviceClass,
    CoverEntity,
    CoverEntityFeature,
)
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
    """Set up covers for devices with blind position data."""
    coordinator = entry.runtime_data
    async_add_entities(
        SimonIOCover(coordinator, device_id)
        for device_id, device in coordinator.data.items()
        if "blinds" in device.get("multilevel", {})
    )


class SimonIOCover(SimonIOEntity, CoverEntity):
    """Represent Simon iO blinds."""

    _attr_device_class = CoverDeviceClass.BLIND
    _attr_supported_features = (
        CoverEntityFeature.OPEN
        | CoverEntityFeature.CLOSE
        | CoverEntityFeature.SET_POSITION
    )

    def __init__(self, coordinator: SimonIOCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id)
        self._attr_unique_id = f"{device_id}_cover"
        self._attr_name = None

    @property
    def current_cover_position(self) -> int | None:
        """Return current position, where 0 is closed and 100 is open."""
        level = self.device.get("multilevel", {}).get("blinds", {}).get("level")
        return round(level) if isinstance(level, (int, float)) else None

    @property
    def is_closed(self) -> bool | None:
        """Return whether the blind is fully closed."""
        position = self.current_cover_position
        return position == 0 if position is not None else None

    async def async_open_cover(self, **kwargs: Any) -> None:
        """Open the blind."""
        await self._async_set_position(100)

    async def async_close_cover(self, **kwargs: Any) -> None:
        """Close the blind."""
        await self._async_set_position(0)

    async def async_set_cover_position(self, **kwargs: Any) -> None:
        """Move the blind to a requested position."""
        await self._async_set_position(kwargs[ATTR_POSITION])

    async def _async_set_position(self, position: int) -> None:
        device = await self.coordinator.client.async_set_cover_position(
            self.device_id, position
        )
        self.coordinator.async_update_device(device)
