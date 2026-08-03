"""Asynchronous client for the confirmed Simon Hub Pro local API."""

from __future__ import annotations

from typing import Any

from aiohttp import ClientError, ClientResponse, ClientSession, ClientTimeout


class SimonIOError(Exception):
    """Base Simon iO API error."""


class SimonIOAuthenticationError(SimonIOError):
    """The hub rejected the configured credential."""


class SimonIOConnectionError(SimonIOError):
    """The hub could not be reached or returned an invalid response."""


class SimonIOClient:
    """Client for the documented subset of the Simon Hub Pro API."""

    def __init__(
        self,
        session: ClientSession,
        host: str,
        port: int,
        credential: str,
        *,
        request_timeout: float = 10.0,
    ) -> None:
        self._session = session
        self._host = host.strip().rstrip("/")
        self._port = port
        self._credential = credential.strip()
        self._timeout = ClientTimeout(total=request_timeout)

    @property
    def base_url(self) -> str:
        """Return the API base URL."""
        host = self._host
        if not host.startswith(("http://", "https://")):
            host = f"http://{host}"
        return f"{host}:{self._port}/api/v1"

    @property
    def authorization_header(self) -> str:
        """Return a normalized Basic authorization value."""
        if self._credential.lower().startswith("basic "):
            return f"Basic {self._credential[6:].strip()}"
        return f"Basic {self._credential}"

    async def async_validate(self) -> None:
        """Validate connectivity and authentication without retaining the token."""
        token = await self._async_request("GET", "/installation/hardware-token")
        if not isinstance(token, str) or not token:
            raise SimonIOConnectionError("The hub returned an invalid hardware token")

    async def async_get_device(self, device_id: str) -> dict[str, Any]:
        """Read a single device from the confirmed per-device endpoint."""
        data = await self._async_request("GET", f"/devices/{device_id}")
        if not isinstance(data, dict) or data.get("id") != device_id:
            raise SimonIOConnectionError(
                f"The hub returned invalid data for device {device_id}"
            )
        return data

    async def async_get_devices(self) -> dict[str, dict[str, Any]]:
        """Read and validate the complete local device inventory."""
        data = await self._async_request("GET", "/devices")
        if not isinstance(data, list) or not data:
            raise SimonIOConnectionError(
                "The hub returned an empty or invalid device inventory"
            )

        devices: dict[str, dict[str, Any]] = {}
        for device in data:
            if not isinstance(device, dict):
                raise SimonIOConnectionError(
                    "The hub returned an invalid device inventory item"
                )
            device_id = device.get("id")
            if not isinstance(device_id, str) or not device_id:
                raise SimonIOConnectionError(
                    "The hub returned a device without a valid ID"
                )
            if device_id in devices:
                raise SimonIOConnectionError(
                    f"The hub returned duplicate device ID {device_id}"
                )
            devices[device_id] = device
        return devices

    async def async_patch_device(
        self, device_id: str, changes: dict[str, Any]
    ) -> dict[str, Any]:
        """Apply a confirmed PATCH payload and return the updated device."""
        data = await self._async_request("PATCH", f"/devices/{device_id}", json=changes)
        if not isinstance(data, dict) or data.get("id") != device_id:
            raise SimonIOConnectionError(
                f"The hub returned invalid data for device {device_id}"
            )
        return data

    async def async_set_switch(self, device_id: str, state: bool) -> dict[str, Any]:
        """Set an on/off device state."""
        return await self.async_patch_device(
            device_id, {"switch": {"default": {"state": state}}}
        )

    async def async_set_cover_position(
        self, device_id: str, position: int
    ) -> dict[str, Any]:
        """Set a blind position between fully closed (0) and open (100)."""
        position = max(0, min(100, int(position)))
        return await self.async_patch_device(
            device_id, {"multilevel": {"blinds": {"level": position}}}
        )

    async def _async_request(self, method: str, path: str, **kwargs: Any) -> Any:
        """Perform an authenticated JSON request."""
        headers = {
            "Accept": "application/json",
            "Authorization": self.authorization_header,
        }
        if "json" in kwargs:
            headers["Content-Type"] = "application/json"

        try:
            async with self._session.request(
                method,
                f"{self.base_url}{path}",
                headers=headers,
                timeout=self._timeout,
                **kwargs,
            ) as response:
                await self._raise_for_status(response)
                return await response.json(content_type=None)
        except SimonIOError:
            raise
        except (TimeoutError, ClientError, ValueError) as err:
            raise SimonIOConnectionError(str(err)) from err

    @staticmethod
    async def _raise_for_status(response: ClientResponse) -> None:
        """Map HTTP failures to stable integration exceptions."""
        if response.status in (401, 403):
            await response.read()
            raise SimonIOAuthenticationError(
                f"The hub rejected authentication ({response.status})"
            )
        if response.status >= 400:
            body = (await response.text())[:200]
            raise SimonIOConnectionError(
                f"Hub request failed with HTTP {response.status}: {body}"
            )
