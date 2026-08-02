# Simon iO Local for Home Assistant

`Simon iO Local` is an experimental custom integration that controls compatible
Simon iO devices directly through the HTTP API exposed by a Simon Hub Pro. It
does not require the Simon cloud for normal polling or device commands.

## Supported in this initial release

- On/off devices exposed as Home Assistant lights.
- Blinds exposed as covers with position control.
- Per-device power readings exposed as sensors.
- UI configuration, coordinated local polling, diagnostics, and clear
  authentication/connection errors.

## Important limitation

The installation-wide inventory endpoint has not yet been confirmed. This
release therefore asks for one or more device IDs (for example,
`wifi-1_1,wifi-2_1`) and reads each device through the confirmed endpoint:

```text
GET /api/v1/devices/<device_id>
```

No unverified inventory endpoint is used. The API client is intentionally
structured so discovery can be added later without changing the entity model.

## Installation

### HACS custom repository

1. In HACS, open **Integrations** and add this repository as a custom repository.
2. Install **Simon iO Local**.
3. Restart Home Assistant.

### Manual

Copy `custom_components/simon_io` into the `custom_components` directory of
your Home Assistant configuration and restart Home Assistant.

## Configuration

Go to **Settings → Devices & services → Add integration → Simon iO Local** and
provide:

- Hub host or IP address.
- API port (default `8000`).
- The Basic credential used by your own Simon installation. Both the Base64
  value and the complete `Basic <value>` form are accepted. The UI masks this
  field; Home Assistant stores it in the config entry.
- A comma-separated list of device IDs.
- Polling interval in seconds (default `5`).

Treat the Basic credential as a password. Do not paste it into issues, logs,
screenshots, packet captures, or commits.

## Confirmed API surface

```text
GET   /api/v1/installation/hardware-token
GET   /api/v1/devices/<device_id>
PATCH /api/v1/devices/<device_id>
```

Switch payload:

```json
{"switch":{"default":{"state":true}}}
```

Blind position payload:

```json
{"multilevel":{"blinds":{"level":50}}}
```

All examples and tests use fictional names, documentation-only IP addresses,
fake MAC addresses, and invalid credentials. The repository must never contain
real household inventory, credentials, tokens, captures, or diagnostics.

## Development

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
ruff check .
pytest
```

## Status

This project documents an independently observed, undocumented local API. It is
not affiliated with or endorsed by Simon. API behaviour may differ between hub
or device firmware versions.
