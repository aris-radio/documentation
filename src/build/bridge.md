# Home Assistant and MQTT

*Since version 2.2.*

A module connected to the computer that runs Home Assistant is enough to have there every ARIS sensor within reach of the network. It needs no
cloud and no account.

```text
sensor ))) relay ))) module ── USB ── arisr bridge ── MQTT ── Home Assistant
```

## Start it

You need an MQTT broker. In Home Assistant it is the *Mosquitto broker* add-on, with a user for the bridge.

```bash
pip install './python[mqtt]'          # inside lib-arisr-c
export ARISR_PORT=/dev/ttyUSB0
arisr bridge --broker homeassistant.local --user aris
```

It asks for the password of that user, or takes it from the variable `ARIS_MQTT_PASSWORD`. What you should see:

```text
from the radio to homeassistant.local, topics aris/#
```

Now, from another module:

```bash
arisr measure temperature=21.5 battery=80
```

In *Settings → Devices*, under MQTT, there is a new device called *ARIS* and the last digits of its address, with a temperature and a battery.

## Topics

| Topic | Content |
|---|---|
| `aris/bridge/status` | `online` or `offline` |
| `aris/<mac>/<quantity>` | Last value. Channel 1 of `switch` is `switch_1` |
| `aris/<mac>/position` | `{"latitude": …, "longitude": …}` |
| `aris/<mac>/message` | Any other message: text, hexadecimal, type and hops |
| `aris/<mac>/link` | Signal, hops and next hop, every minute |
| `aris/<mac>/switch/set`, `aris/<mac>/level/set` | **Write here** to order something: `ON`, `OFF`, or a number |
| `aris/<mac>/send` | **Write here** to send a text to that node |

`<mac>` is the address without colons: `021122334455`.

## Safety

* Messages that nobody signed do not go through. `--public` lets them pass, for a public network: anybody can forge them.
* Whoever can write in the broker can give orders by radio. Give it a password, or use `--read-only`.
* If the broker is not in the same house, use `--tls`.
* An order that was left *retained* in the broker is ignored, so that a door does not open again when the bridge restarts.

## Leave it running

On Linux, `/etc/systemd/system/aris-bridge.service`:

```ini
[Unit]
After=network-online.target

[Service]
Environment=ARISR_PORT=/dev/ttyUSB0
EnvironmentFile=/etc/aris-bridge.env
ExecStart=/usr/local/bin/arisr bridge --broker localhost --user aris
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Write `ARIS_MQTT_PASSWORD=…` in `/etc/aris-bridge.env`, readable only by root, and start it with `systemctl enable --now aris-bridge`.

## State

Tested against a real broker with a simulated module, and the module's side in an emulator. Nobody has tried it yet with real radio and a real
Home Assistant: [tell us](https://github.com/aris-radio/lib-arisr-c/issues) if you do.
