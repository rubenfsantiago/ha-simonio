"""Constants for Simon iO Local."""

from typing import Final

from homeassistant.const import Platform

DOMAIN: Final = "simon_io"
NAME: Final = "Simon iO Local"

CONF_CREDENTIAL: Final = "credential"
CONF_DEVICE_IDS: Final = "device_ids"
CONF_SCAN_INTERVAL: Final = "scan_interval"

DEFAULT_PORT: Final = 8000
DEFAULT_SCAN_INTERVAL: Final = 5
MIN_SCAN_INTERVAL: Final = 1
MAX_SCAN_INTERVAL: Final = 300

PLATFORMS: Final = [Platform.LIGHT, Platform.COVER, Platform.SENSOR]


def parse_device_ids(value: str | list[str] | tuple[str, ...]) -> list[str]:
    """Return normalized, de-duplicated device IDs."""
    raw_values = value.split(",") if isinstance(value, str) else value
    return list(dict.fromkeys(item.strip() for item in raw_values if item.strip()))
