"""Tests for the confirmed Simon iO HTTP API client."""

from __future__ import annotations

import pytest

HOST = "192.0.2.10"
PORT = 8000
CREDENTIAL = "ZmFrZTpudWxs"
DEVICE_ID = "wifi-1_1"


def _device(state: bool = False) -> dict:
    return {
        "id": DEVICE_ID,
        "name": "Office",
        "roomId": "1",
        "deviceInfo": {
            "reference": "00000000",
            "wifi": {"ip": "192.0.2.20", "mac": "001122334455"},
            "sensors": {
                "multilevel": [
                    {
                        "id": "power",
                        "type": "power",
                        "unit": "W",
                        "value": 12.3,
                    }
                ]
            },
        },
        "switch": {"default": {"state": state}},
    }


@pytest.mark.asyncio
async def test_validate_and_read_device(api_module, fake_response, fake_session):
    session = fake_session(
        fake_response(200, "fake-hardware-token"),
        fake_response(200, _device(True)),
    )
    client = api_module.SimonIOClient(session, HOST, PORT, CREDENTIAL)
    await client.async_validate()
    device = await client.async_get_device(DEVICE_ID)

    assert device["name"] == "Office"
    assert device["switch"]["default"]["state"] is True


@pytest.mark.asyncio
async def test_get_devices_uses_global_inventory(
    api_module, fake_response, fake_session
):
    second_device = {**_device(), "id": "wifi-2_1", "name": "Kitchen"}
    session = fake_session(fake_response(200, [_device(True), second_device]))
    client = api_module.SimonIOClient(session, HOST, PORT, CREDENTIAL)

    devices = await client.async_get_devices()

    assert list(devices) == [DEVICE_ID, "wifi-2_1"]
    assert devices[DEVICE_ID]["name"] == "Office"
    assert session.requests[0]["method"] == "GET"
    assert session.requests[0]["url"] == f"http://{HOST}:{PORT}/api/v1/devices"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "payload",
    [
        [],
        {},
        ["not-a-device"],
        [{"name": "Missing ID"}],
        [{"id": DEVICE_ID}, {"id": DEVICE_ID}],
    ],
)
async def test_get_devices_rejects_invalid_inventory(
    api_module, fake_response, fake_session, payload
):
    session = fake_session(fake_response(200, payload))
    client = api_module.SimonIOClient(session, HOST, PORT, CREDENTIAL)

    with pytest.raises(api_module.SimonIOConnectionError):
        await client.async_get_devices()


@pytest.mark.asyncio
@pytest.mark.parametrize("state", [True, False])
async def test_set_switch_uses_confirmed_patch(
    api_module, fake_response, fake_session, state
):
    url = f"http://{HOST}:{PORT}/api/v1/devices/{DEVICE_ID}"
    session = fake_session(fake_response(200, _device(state)))
    client = api_module.SimonIOClient(session, HOST, PORT, f"Basic {CREDENTIAL}")
    device = await client.async_set_switch(DEVICE_ID, state)

    assert device["switch"]["default"]["state"] is state
    request = session.requests[0]
    assert request["method"] == "PATCH"
    assert request["url"] == url
    assert request["json"] == {"switch": {"default": {"state": state}}}
    assert request["headers"]["Authorization"] == f"Basic {CREDENTIAL}"


@pytest.mark.asyncio
async def test_set_cover_clamps_position(api_module, fake_response, fake_session):
    device = {**_device(), "multilevel": {"blinds": {"level": 100}}}
    url = f"http://{HOST}:{PORT}/api/v1/devices/{DEVICE_ID}"
    session = fake_session(fake_response(200, device))
    client = api_module.SimonIOClient(session, HOST, PORT, CREDENTIAL)
    result = await client.async_set_cover_position(DEVICE_ID, 150)

    assert result["multilevel"]["blinds"]["level"] == 100
    request = session.requests[0]
    assert request["url"] == url
    assert request["json"] == {"multilevel": {"blinds": {"level": 100}}}


@pytest.mark.asyncio
@pytest.mark.parametrize("status", [401, 403])
async def test_authentication_errors_are_explicit(
    api_module, fake_response, fake_session, status
):
    session = fake_session(fake_response(status, {}))
    client = api_module.SimonIOClient(session, HOST, PORT, CREDENTIAL)
    with pytest.raises(api_module.SimonIOAuthenticationError):
        await client.async_validate()


@pytest.mark.asyncio
async def test_timeout_is_a_connection_error(api_module, fake_session):
    session = fake_session(TimeoutError())
    client = api_module.SimonIOClient(session, HOST, PORT, CREDENTIAL)
    with pytest.raises(api_module.SimonIOConnectionError):
        await client.async_validate()
