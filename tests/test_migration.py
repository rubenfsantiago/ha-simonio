"""Tests for Simon iO config entry migration."""

from __future__ import annotations

import sys
from base64 import b64encode
from pathlib import Path
from types import SimpleNamespace

import pytest
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_PORT, CONF_USERNAME

sys.path.insert(0, str(Path(__file__).parents[1]))

from custom_components.simon_io import async_migrate_entry
from custom_components.simon_io.const import (
    CONF_CREDENTIAL,
    CONF_DEVICE_IDS,
    CONF_SCAN_INTERVAL,
)


class FakeConfigEntries:
    """Record config entry updates."""

    def __init__(self) -> None:
        self.update: dict | None = None

    def async_update_entry(self, entry, **kwargs) -> None:
        self.update = kwargs


@pytest.mark.asyncio
async def test_migrate_username_password_entry() -> None:
    config_entries = FakeConfigEntries()
    hass = SimpleNamespace(config_entries=config_entries)
    entry = SimpleNamespace(
        version=1,
        minor_version=1,
        data={
            CONF_HOST: "192.0.2.10",
            CONF_PORT: 8000,
            CONF_USERNAME: "admin",
            CONF_PASSWORD: "fake-password",
        },
        options={},
    )

    assert await async_migrate_entry(hass, entry)
    assert config_entries.update is not None
    data = config_entries.update["data"]
    expected = b64encode(b"admin:fake-password").decode()
    assert data[CONF_CREDENTIAL] == expected
    assert CONF_USERNAME not in data
    assert CONF_PASSWORD not in data
    assert config_entries.update["minor_version"] == 2


@pytest.mark.asyncio
async def test_migrate_manual_device_ids_entry() -> None:
    config_entries = FakeConfigEntries()
    hass = SimpleNamespace(config_entries=config_entries)
    entry = SimpleNamespace(
        version=1,
        minor_version=1,
        data={
            CONF_HOST: "192.0.2.10",
            CONF_PORT: 8000,
            CONF_CREDENTIAL: "ZmFrZTpmYWtl",
            CONF_DEVICE_IDS: "wifi-1_1,wifi-2_1",
            CONF_SCAN_INTERVAL: 5,
        },
        options={CONF_DEVICE_IDS: "wifi-1_1"},
    )

    assert await async_migrate_entry(hass, entry)
    assert config_entries.update is not None
    assert CONF_DEVICE_IDS not in config_entries.update["data"]
    assert CONF_DEVICE_IDS not in config_entries.update["options"]
    assert config_entries.update["data"][CONF_CREDENTIAL] == "ZmFrZTpmYWtl"
