"""Power sensors for Simon iO devices."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import UnitOfPower
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import SimonIOConfigEntry
from .coordinator import SimonIOCoordinator
from .entity import SimonIOEntity

PARALLEL_UPDATES = 0


def _power_sensor(device: dict[str, Any]) -> dict[str, Any] | None:
    sensors = device.get("deviceInfo", {}).get("sensors", {}).get("multilevel", [])
    return next(
        (
            sensor
            for sensor in sensors
            if sensor.get("id") in ("power", "potency") or sensor.get("type") == "power"
        ),
        None,
    )


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SimonIOConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up power sensors."""
    coordinator = entry.runtime_data
    async_add_entities(
        SimonIOPowerSensor(coordinator, device_id)
        for device_id, device in coordinator.data.items()
        if _power_sensor(device) is not None
    )


class SimonIOPowerSensor(SimonIOEntity, SensorEntity):
    """Expose the instantaneous power reported by a Simon iO device."""

    _attr_device_class = SensorDeviceClass.POWER
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_native_unit_of_measurement = UnitOfPower.WATT
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_translation_key = "power"

    def __init__(self, coordinator: SimonIOCoordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id)
        self._attr_unique_id = f"{device_id}_power"

    @property
    def native_value(self) -> float | int | None:
        """Return current power in watts."""
        sensor = _power_sensor(self.device)
        return sensor.get("value") if sensor else None
