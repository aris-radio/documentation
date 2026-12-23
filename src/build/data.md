# ARIS Data

*Since version 2.2.*

A thermometer of one maker and a valve of another can only work together if both write *temperature* in the same way. ARIS Data is that
common language: a table of quantities and a way to write them in a few bytes.

```bash
arisr measure temperature=21.5 battery=80
```

is a message of 7 bytes that any ARIS device understands:

```text
01 20 08 66   04 00 50
│  │  └ 2150 = 21.50 °C
│  └ 2 bytes, channel 0
└ temperature
```

## Format

A message with ARIS Data is a *typed message*: a chunk of OPT 6 whose payload starts with a type of 2 bytes ([specification](../inside/protocol.md)).

| Type | Meaning |
|---|---|
| `0x0001` | Measurements: *this is what I have* |
| `0x0002` | Commands: *set this* |
| `0x0003`–`0x00FF` | Reserved for the standard |
| `0x0100`–`0xFEFF` | Private formats, given to manufacturers |
| `0xFF00`–`0xFFFF` | Experiments. Never in a product |

After the type comes any number of quantities, one after another:

| Bytes | Content |
|---|---|
| 1 | Quantity, from the table below |
| 1 | Bits 7–5: size of the value minus one. Bits 4–0: channel, 0 to 31 |
| 1 to 8 | Value: whole number in two's complement, big endian |

* The **channel** tells apart several of the same kind: the two relays of a device are `switch` channels 0 and 1.
* The sender should use the fewest bytes that hold the value. The receiver must accept any size.
* A receiver must **skip** the quantities it does not know, thanks to their size, and go on with the rest. That is how the table can grow
  without breaking old devices.
* If the last quantity is cut, the receiver must discard the whole message.

## Quantities

The value is sent multiplied by the number in *Steps per unit*.

| Code | Name | Unit | Steps per unit |
|---|---|---|---|
| 1 | `temperature` | °C | 100 |
| 2 | `humidity` | % | 100 |
| 3 | `pressure` | hPa | 100 |
| 4 | `battery` | % | 1 |
| 5 | `voltage` | V | 1 000 |
| 6 | `current` | A | 1 000 |
| 7 | `power` | W | 1 000 |
| 8 | `energy` | kWh | 1 000 |
| 9 | `illuminance` | lx | 1 |
| 10 | `co2` | ppm | 1 |
| 11 | `pm2_5` | µg/m³ | 10 |
| 12 | `pm10` | µg/m³ | 10 |
| 13 | `soil_moisture` | % | 100 |
| 14 | `distance` | m | 1 000 |
| 15 | `speed` | m/s | 100 |
| 16 | `direction` | ° | 10 |
| 17 | `rain` | mm | 10 |
| 18 | `weight` | kg | 1 000 |
| 19 | `volume` | m³ | 1 000 |
| 20 | `flow` | L/min | 100 |
| 21 | `sound` | dB | 10 |
| 22 | `ph` | — | 100 |
| 23 | `conductivity` | µS/cm | 1 |
| 24 | `acceleration` | m/s² | 1 000 |
| 32 | `switch` | — | 1 |
| 33 | `open` | — | 1 |
| 34 | `motion` | — | 1 |
| 35 | `leak` | — | 1 |
| 36 | `smoke` | — | 1 |
| 37 | `alarm` | — | 1 |
| 38 | `presses` | — | 1 |
| 39 | `level` | % | 1 |
| 48 | `position` | ° | 10 000 000 |
| 49 | `altitude` | m | 100 |
| 50 | `uptime` | s | 1 |
| 51 | `time` | s | 1 |
| 192–255 | private | the maker decides | |

* `switch`, `open`, `motion`, `leak`, `smoke` and `alarm`: 0 no, 1 yes. `open` = 1 is an open door.
* `position` always has 8 bytes: latitude and longitude, 4 bytes each.
* `energy`, `volume`, `rain` and `presses` are totals since the device started: they only go up.
* `time` is seconds since 1970, UTC.

## Commands

A device that receives `0x0002` tries to reach the value: `switch` = 1 turns it on.

* It must obey only **authenticated** messages addressed to it, never those of a public network.
* It should answer with a measurement of the same quantity, so that whoever ordered it knows the result.
* What it cannot set, it ignores.

## In your program

**Python**

```python
from arisr import Module, data

with Module("/dev/ttyUSB0") as m:
    m.send(data.pack(temperature=21.5, battery=80, switch=[1, 0]), type=data.MEASURES)
    for msg in m.messages():
        if msg.type == data.MEASURES and msg.authenticated:
            for q in data.unpack(msg.data):
                print(msg.origin, q.name, q.value, q.unit)
```

**C**, also on a small microcontroller:

```c
uint8_t b[32];
size_t n = 0;
n = arisr_put(b, sizeof b, n, ARISR_TEMPERATURE, 0, 2150);
n = arisr_put(b, sizeof b, n, ARISR_BATTERY, 0, 80);
arisr_send_typed(&a, 0, NULL, ARISR_MEASURES, b, n, 0);
```

`arisr_next()` reads them one by one.

## A quantity is missing

Open an issue in [`documentation`](https://github.com/aris-radio/documentation/issues) with its name, unit and precision. Meanwhile use a
private one, from 192: other makers will skip it without harm.
