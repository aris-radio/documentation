# First test on real radio

The firmware has only run in an emulator. This is how to take it to the air with development boards, before building the ARISR module,
and what to write down so that the result is useful to everybody.

## Parts, for two nodes

| Quantity | Part | Notes |
|---|---|---|
| 2 | "Blue Pill" board, STM32F103C8, or "Black Pill", STM32F411CE | One firmware for each: `firmware-stm32f1xx`, `firmware-stm32f4xx` |
| 2 | SX1276 module for your band, such as RFM95W-868S2 | An SX1262 or LLCC68 does **not** work: other chip, other driver |
| 2 | Antenna for that band | A 433 MHz antenna is not good for 868 MHz |
| 2 | USB to serial adapter **at 3.3 V** | The USB connector of the boards only gives power |
| 1 | ST-Link V2 | To load the firmware |
| 2 | 100 nF and 10 µF capacitors | Between 3.3 V and GND, next to the radio |

## Wiring of each node

| Radio | Board | | Serial adapter | Board |
|---|---|---|---|---|
| 3.3V | 3V3 | | GND | GND |
| GND | GND | | RX | PA9 |
| NSS | PA4 | | TX | PA10 |
| SCK | PA5 | | | |
| MISO | PA6 | | | |
| MOSI | PA7 | | | |
| RESET | PA3 | | | |
| DIO0 | PB0 | | | |
| DIO1 | PB5 | | | |

* The radio takes 3.3 V, **never 5 V**.
* **Antenna first, power later**. Transmitting without an antenna can destroy the radio.
* Keep the wires of the radio shorter than 10 cm.
* Power each board from only one source: USB or the adapter, not both.

## First contact

Two nodes on the table, 2 or 3 metres apart and at the lowest power: too close, a receiver saturates and it looks like a fault.

```bash
cd firmware-stm32f1xx && make && ./FLASH.sh swd      # once with each board; or load the .hex of its Releases page
pip install ./lib-arisr-c/python
arisr keygen
arisr --port /dev/ttyUSB0 info                       # "unprovisioned" is right the first time; "no radio" is the wiring
arisr --port /dev/ttyUSB0 config --net-a ARIS --region EU868 --sf 7 --power 2
arisr --port /dev/ttyUSB1 config --net-a ARIS --region EU868 --sf 7 --power 2
arisr --port /dev/ttyUSB0 peers                      # the other one, within two minutes
```

Both must have the same network, key, region and SF. On macOS the ports are called `/dev/cu.usbserial-…`, on Windows `COM3`.

| What happens | Look at |
|---|---|
| `the module does not answer` | RX and TX swapped, GND not joined, adapter at 5 V |
| `state` is `no radio` (fast blink) | NSS, SCK, MISO, MOSI, RESET, supply of the radio |
| Both run, `peers` is empty | Key or SF different, DIO0, antenna, module for another band |
| `auth_fail` grows in `arisr stats` | The keys are different |

## Range

One node stays still. With the other and a computer, walk away from it:

```bash
arisr --port /dev/ttyUSB0 range --to <MAC of the still node> --count 20 --interval 25 --csv place-1-sf7.csv
```

For each message it says whether it arrived, how many transmissions it needed and the signal of the answer. *Delivered* measures the
protocol, which repeats what gets lost. **Transmissions** measure the radio: 20 messages in 20 transmissions is a good link; in 40, one at the edge.

In EU868 a node may transmit 1 % of the time. With messages of 16 bytes, and half of that time for discovery:

| SF | Time on air | `--interval`, at least |
|---|---|---|
| 7 | 0.12 s | 25 |
| 9 | 0.41 s | 85 |
| 10 | 0.74 s | 150 |
| 12 | 2.96 s | 600 |

The firmware enforces the limit on average and lets short bursts through. If the interval is shorter than in the table for long, the messages wait in
the module and the times measured stop meaning anything. Above SF10 also raise the discovery period, `--hello-s 600`.

## What to write down

Board and radio, antenna and its height, region, SF, power, distance, whether both see each other, weather, the CSV files, and `arisr info` and
`arisr stats` of both nodes. Open an issue in [documentation](https://github.com/aris-radio/documentation/issues), also if it went
badly: a failure explained is worth as much as a record. Leave out keys and exact places that you do not want to publish.

## Later

1. Three nodes, with the ends out of reach of each other: the message must arrive through the one in the middle.
2. One night running: `failed`, `auth_fail` and `dropped` in `arisr stats`.
3. Cut the power while it sends, many times: it must start again and be heard.
4. The SPI port of the host, which could not be emulated.
