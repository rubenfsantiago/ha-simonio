"""Shared Simon iO entity model."""

from __future__ import annotations

from typing import Any

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import SimonIOCoordinator


class SimonIOEntity(CoordinatorEntity[SimonIOCoordinator]):
    """Base entity backed by coordinator memory."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: SimonIOCoordinator, device_id: str) -> None:
        super().__init__(coordinator)
        self.device_id = device_id
        device = coordinator.data[device_id]
        info = device.get("deviceInfo", {})
        upgrade = info.get("upgradeDetails", {})
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            manufacturer="Simon",
            model=info.get("reference"),
            name=device.get("name", device_id),
            sw_version=upgrade.get("firmwareVersion"),
            hw_version=upgrade.get("hardwareVersion"),
        )

    @property
    def device(self) -> dict[str, Any]:
        """Return current device data from coordinator memory."""
        return self.coordinator.data.get(self.device_id, {})

    @property
    def available(self) -> bool:
        """Return whether the coordinator has current data for this device."""
        return super().available and self.device_id in self.coordinator.data
