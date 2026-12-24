# The host interface, byte by byte

What the host and the module say to each other. You only need this page to write a driver in another language, or out of curiosity. The reference is
[`arisr_host.h`](https://github.com/aris-radio/firmware-core/blob/main/include/arisr_host.h).

## The frame

Everything, in both directions, travels in frames like this one. Numbers are big endian.

| Bytes | Content |
|---|---|
| 1 | `0xA5` |
| 2 | Length: type + payload |
| 1 | Type |
| n | Payload |
| 2 | CRC-16 CCITT of the length, the type and the payload |

The CRC has polynomial `0x1021` and initial value `0xFFFF`, neither reflected nor inverted. With the text `123456789` it gives `0x29B1`.

Over serial: 115200 baud, 8 bits, no parity, one stop bit. Over [SPI](arduino.md#how-spi-is-used-here), the same bytes.

## Asking who it is

No driver, only bytes:

```python
{{#include ../../listings/by_hand.py}}
```

<div class="see">

```text
-> a5 00 01 01 ef 8c
<- a5 00 1d 81 04 00 03 00 b2 ab fe 75 4f e8 00 07 33 c1 34 e0 00 01 e8 48 01 08 00 32 2e 31 2e 30 85 e5
MAC b2:ab:fe:75:4f:e8 firmware 2.4.0
```

You may see another frame before the answer, for example `a5 00 02 c4 …`: a report that the module had pending.

</div>

Hence the first rule of a driver: **a report may come at any time**, also between a question and its answer.

And the second: **a frame may be cut in half**, if the module restarts or a cable moves. When nothing has come for 300 ms in the middle of a frame, forget it and look for `a5` in what came behind. The module does the same with yours.

## Orders

| Type | Name | Payload | Answer |
|---|---|---|---|
| `0x01` | INFO | | `0x81`, [below](#answer-to-info) |
| `0x02` | SET_CONFIG | Items: id (1), length (1), value | OK. All are accepted or none |
| `0x03` | SAVE | | OK, and the module restarts |
| `0x04` | GET_CONFIG | | `0x84`, the same items. Keys never come back |
| `0x10` | SEND | flags (1), net (1), n (1), n addresses (6 each), data | `0x90`, handle (2) |
| `0x11` | SEND_COURIER | net (1), destination network (4), address (6), data | `0x91`, handle (2) |
| `0x12` | SET_KEY | address (6), administration key (16), serial (6), net (1), next key (16) | `0x92`, handle (2). Then a KEY_RESULT |
| `0x13` | USE_KEY | net (1) | OK |
| `0x20` | PEERS | | `0xA0`, 29 bytes for each node |
| `0x21` | STATS | | `0xA1`, eleven counters of 4 bytes |
| `0x30` | MONITOR | 1 or 0 | OK. Reports each chunk, or stops. If there is no room for everything, messages go first and the report of a chunk is lost |

The answer to an order is its type plus `0x80`, or one of these two:

| Type | Name | Payload |
|---|---|---|
| `0xF0` | OK | Type of the order |
| `0xF1` | ERROR | Type of the order, [error](#errors) |

The flags of SEND: 1 reliable, 2 urgent, 8 typed: then the data starts with its [type](data.md) (2).

## Reports

They come without being asked.

| Type | Name | Payload |
|---|---|---|
| `0xC0` | MESSAGE | net (1), authenticated (1), hops (1), origin network (4), origin (6), destination (6), data |
| `0xC1` | RESULT | handle (2), 1 delivered or 0 lost |
| `0xC2` | PEER | net (1), address (6), reachable (1), metric (1): a route has changed |
| `0xC3` | CHUNK | 1 transmitted or 0 received, radio (1), RSSI (2, signed), SNR (1, signed), the chunk |
| `0xC4` | READY | state (1). Once, after each start, and again if a radio that was missing appears |
| `0xC5` | KEY_RESULT | address (6), error (1). 0 is stored |
| `0xC6` | TYPED | As MESSAGE, with the [type](data.md) (2) before the data |

## Answer to INFO

board (1), state (1), protocol (1), role (1), address (6), region (1), SF (1), frequency in Hz (4), bandwidth in Hz (4), radios as a bit mask (1), longest message (2), firmware version as text.

Board 1 is the STM32F103 and 4 the STM32F411. State: 0 running, 1 without network, 2 without radio.

## Answer to PEERS

For each node: net (1), flags (1), role (1), metric (1), SNR (1, signed), RSSI (2, signed), usual time in ms (2), address (6), next hop (6), latitude (4, signed), longitude (4, signed).

Flags: bit 0 there is a route, bit 1 it is a neighbour, bit 2 authenticated. Metric 64 is unreachable. Coordinates are in 10⁻⁷ degrees.

## Configuration items

| Id | Setting | Value |
|---|---|---|
| 1 | Role | 1 byte: 0 node, 1 relay, 2 repeater, 3 courier |
| 2 | Forwards for others | 1 byte |
| 3 | Accepts versions 1 and 2 | 1 byte |
| 4 | Region | 1 byte, in the order of [the table](regions.md#the-regions) from 0 |
| 5 | SF | 1 byte, 7 to 12 |
| 6 | Power | 1 byte, 2 to 20 dBm |
| 7 | Seconds between HELLOs | 2 bytes, at least 5 |
| 8 | Position | latitude (4), longitude (4) |
| 9 | Address | 6 bytes, the first one even |
| 10, 11 | Network A, network B | identifier (4) and key (16). Without a key it is public. Empty removes it |
| 12, 13 | Frequency of A and of B | Hz (4), 0 for that of the region |
| 14 | Lowest counter | 4 bytes, write only: [why](keys.md#the-counter-and-the-clock) |
| 15 | Administration key | 16 bytes, or empty for none. It reads back as 0 or 1 |
| 16 | Radio | 1 byte: 0 LoRa, 1 FSK50. INFO then says SF 0 |
| 17, 18, 19 | Radio, region and SF of the second radio | As 16, 4 and 5. Empty: like the first one. From firmware 2.4 |

They take effect after SAVE.

## Errors

| Number | Meaning |
|---|---|
| 6 | Invalid argument |
| 10 | Message too long |
| 11 | Address that is not valid for one node |
| 13 | Truncated |
| 14 | Unknown version |
| 15 | Authentication failed |
| 16 | Old copy |
| 17 | No resources: too many messages at the same time, or the memory could not be written |
| 18 | Not possible in this role or state |

The rest are in `lib_arisr_err.h` of [lib-protoarisr-c](https://github.com/aris-radio/lib-protoarisr-c), and do not normally reach the host.

## Four rules for a driver

1. Look for `0xA5`. If the length is absurd or the CRC does not fit, move on by **one** byte and look again. The byte that looked like a start may have been data.
2. Do not leave more than 0.3 seconds in the middle of a frame: the module forgets the half that it had.
3. Keep the reports that arrive while you wait for an answer. Do not throw them away.
4. The module discards whole reports, never pieces, if you do not read. What you read is always complete.
