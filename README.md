# Simon iO Local for Home Assistant

`Simon iO Local` is an experimental custom integration that controls compatible
Simon iO devices directly through the HTTP API exposed by a Simon Hub Pro. It
does not require the Simon cloud for normal polling or device commands.

## Supported in version 0.2.0

- Automatic local discovery with one `GET /api/v1/devices` request.
- On/off devices exposed as Home Assistant lights.
- Blinds exposed as covers with position control.
- Per-device power readings exposed as sensors.
- Gateway voltage and current readings exposed as sensors when available.
- UI configuration, coordinated local polling, diagnostics, reauthentication,
  and migration from version 0.1.0.

## Requirements

- A Simon Hub Pro reachable from the Home Assistant network.
- The Hub's local IP address or hostname.
- The Basic credential generated for your own Simon installation.

This project documents an independently observed, undocumented local API. Hub
or device firmware changes may alter its behaviour.

## Installation

### HACS custom repository

1. In HACS, open **Integrations**.
2. Open the menu and select **Custom repositories**.
3. Add this repository URL and select the **Integration** category.
4. Install **Simon iO Local**.
5. Restart Home Assistant.

### Manual installation

1. Download the repository release.
2. Copy `custom_components/simon_io` into the `custom_components` directory of
   your Home Assistant configuration.
3. Confirm the final path is
   `/config/custom_components/simon_io/manifest.json`.
4. Restart Home Assistant.

## Find the Hub address

Look for a client named `SimonHubPro` in the DHCP or connected-device list of
your router. The local hostname `simonhubpro.local` may also work when mDNS is
available. Reserve the address in your router so it does not change.

The API normally listens on TCP port `8000`.

## Obtain your Basic credential

The Simon app sends a Basic authorization header to the Hub's local API. On an
iPhone, it can be observed with an HTTP debugging proxy such as Proxyman:

1. Use only an iPhone, Mac, network, and Simon installation that you own or are
   authorised to administer.
2. Connect the iPhone and Mac to the same network as the Hub.
3. Open Proxyman and follow its **Physical Devices / iOS** setup assistant.
4. In **iPhone → Settings → Wi-Fi → your network → Configure Proxy**, select
   **Manual** and enter the Mac address and proxy port shown by Proxyman
   (commonly `9090`).
5. If required by the proxy assistant, install and explicitly trust its CA
   profile. Remove that profile after the capture if it is no longer needed.
6. Clear the capture, fully close the Simon app, and open it again.
7. Filter requests by the Hub address, port `8000`, or this path:

   ```text
   /api/v1/installation/hardware-token
   ```

8. Open the local request and copy the value of this request header:

   ```text
   Authorization: Basic <Base64 value>
   ```

The integration accepts either the full `Basic <value>` form or just the
Base64 value. Treat it as a password. Never paste it into an issue, screenshot,
diagnostic archive, packet capture, or commit. Disable the iPhone proxy when the
capture is complete.

## Configure Home Assistant

1. Open **Settings → Devices & services → Add integration**.
2. Search for **Simon iO Local**.
3. Enter:
   - Hub hostname or IP address.
   - API port, normally `8000`.
   - Your Basic credential.
   - Polling interval, normally `5` seconds.
4. Submit the form. Compatible devices are discovered automatically.

The integration performs one inventory request per polling interval, regardless
of how many devices are present.

## Verify the inventory manually

This optional command lists only device IDs and names. It prompts for the
credential without placing it directly in the shell command:

```bash
SIMON_HOST='192.0.2.10'
read -s "SIMON_AUTH?Basic credential (Basic ...): "
echo
export SIMON_AUTH

curl -sS \
  "http://$SIMON_HOST:8000/api/v1/devices" \
  -H "Authorization: $SIMON_AUTH" \
  -H "Accept: application/json" |
python3 -c '
import json
import sys

for device in json.load(sys.stdin):
    print(f"{device.get(\"id\", \"-\"):15} {device.get(\"name\", \"Unnamed\")}")
'

unset SIMON_AUTH
```

`192.0.2.10` is a documentation-only example. Replace it with your Hub address.

## Confirmed local API surface

```text
GET   /api/v1/installation/hardware-token
GET   /api/v1/devices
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

## Troubleshooting

- **Cannot connect:** confirm the Hub address, port `8000`, and that Home
  Assistant can reach the Hub network.
- **Invalid authentication / HTTP 401:** capture a fresh Basic credential from
  your own app session and reauthenticate the integration.
- **No devices discovered:** confirm that the authenticated inventory command
  above returns a non-empty JSON list.
- **Duplicate entities after upgrading:** remove earlier REST/YAML Simon
  entities; do not remove the Simon iO Local config entry.

## Privacy and security

All examples and tests use fictional names, documentation-only IP addresses,
fake MAC addresses, and invalid credentials. The repository must never contain
real household inventory, credentials, tokens, captures, or diagnostics.

Diagnostics redact the Hub host, credential, device identifiers, IP addresses,
MAC addresses, SSIDs, room IDs, and device names.

## Development

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
ruff check .
pytest
```

This project is not affiliated with or endorsed by Simon.
