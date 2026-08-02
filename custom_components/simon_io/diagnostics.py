"""Diagnostics for Simon iO Local."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from . import SimonIOConfigEntry
from .const import CONF_CREDENTIAL, CONF_DEVICE_IDS

_PRIVATE_KEYS = {
    "id",
    "ip",
    "mac",
    "name",
    "roomId",
    "ssid",
}


def _redact_inventory(value: Any) -> Any:
    """Recursively remove household-identifying inventory values."""
    if isinstance(value, dict):
        return {
            key: "**REDACTED**" if key in _PRIVATE_KEYS else _redact_inventory(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [_redact_inventory(item) for item in value]
    return value


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: SimonIOConfigEntry
) -> dict[str, Any]:
    """Return privacy-preserving diagnostics for a config entry."""
    return {
        "entry": async_redact_data(
            entry.data, {CONF_CREDENTIAL, CONF_DEVICE_IDS, "host"}
        ),
        "options": async_redact_data(entry.options, {CONF_DEVICE_IDS}),
        "devices": _redact_inventory(entry.runtime_data.data),
        "last_update_success": entry.runtime_data.last_update_success,
    }
