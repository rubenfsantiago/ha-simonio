"""Dependency-light test helpers for the standalone API client."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

import pytest


class FakeResponse:
    """Minimal aiohttp-compatible response used by API client tests."""

    def __init__(self, status: int, payload: Any) -> None:
        self.status = status
        self._payload = payload

    async def json(self, *, content_type: str | None = None) -> Any:
        return self._payload

    async def read(self) -> bytes:
        return self._body()

    async def text(self) -> str:
        return self._body().decode()

    def _body(self) -> bytes:
        if isinstance(self._payload, str):
            return self._payload.encode()
        return json.dumps(self._payload).encode()


class FakeRequestContext:
    """Asynchronous context manager returned by FakeSession.request."""

    def __init__(self, response: FakeResponse) -> None:
        self._response = response

    async def __aenter__(self) -> FakeResponse:
        return self._response

    async def __aexit__(self, *args: Any) -> None:
        return None


class FakeSession:
    """Queue responses and record every outgoing request."""

    def __init__(self, *responses: FakeResponse | Exception) -> None:
        self.responses = list(responses)
        self.requests: list[dict[str, Any]] = []

    def request(self, method: str, url: str, **kwargs: Any) -> FakeRequestContext:
        self.requests.append({"method": method, "url": url, **kwargs})
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return FakeRequestContext(response)


@pytest.fixture(scope="session")
def api_module():
    """Load api.py directly so tests do not need Home Assistant installed."""
    path = Path(__file__).parents[1] / "custom_components" / "simon_io" / "api.py"
    spec = importlib.util.spec_from_file_location("simon_io_api", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def fake_response():
    return FakeResponse


@pytest.fixture
def fake_session():
    return FakeSession
