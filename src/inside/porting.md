# Porting to another microcontroller

The firmware has one door towards the chip: the structure `board_t`. Fill it in and you have an ARIS module on another microcontroller.

If you only want to **use** a module from another chip, you do not need this: that is [a driver of the host](../build/c.md).

## What the chip needs

| | At least | Why |
|---|---|---|
| RAM | 20 KB | 18 KB used with the limits of the STM32F103 |
| Flash | 64 KB | 33 KB of program, two pages for the configuration, and room |
| SPI | One, master, mode 0 | The radio, up to 10 MHz |
| Serial port, or SPI slave | One | The host |
| Pins | NSS, RESET and DIO0 for each radio. With an SX1262, DIO1 instead of DIO0, and BUSY | |
| Flash that the program can erase | Two pages that nothing else uses | Configuration and counters |
| Clock | Milliseconds, with an error under 1 % | Waiting times and duty cycle |

No operating system is needed, nor dynamic memory, nor hardware cryptography. If there is an operating system, everything must be called from the same task.

## The skeleton

It compiles as it is, and does nothing. Fill it in one function at a time.

```c
{{#include ../../listings/new_board.c}}
```

```bash
cc -std=c11 -Wall -Wextra -c -I../firmware-core/include -I../lib-protoarisr-c/include listings/new_board.c
```

## The contract of each function

| Function | Careful with |
|---|---|
| `select`, `xfer` | NSS stays low during a whole operation of several bytes |
| `reset` | Released means **floating or high**. The SX1276 has its own pull-up |
| `busy` | Level of BUSY of an SX1262. Without a wire it must read *true*: use a pull-up. `NULL` if the board has none |
| `dio0` | The level of the pin, not an edge |
| Flash `read`, `erase`, `write` | An erased page must read `0xFF`. `write` receives offsets and lengths in multiples of 4 bytes: if your flash writes bigger units, adapt it there. Return `false` if it fails: the firmware then refuses to transmit rather than repeat a counter |
| `millis` | 32 bits, and it goes on after overflowing |
| `link_space`, `link_write` | A ring that an interrupt empties. The firmware asks for space before writing, and never waits |
| `link_send` | Optional. What was written is a whole frame, and can go out. Needed with SPI: there the host sets the pace, and would read filler in the middle |
| `led` | `on` means lit. If your light is active low, invert it here |
| `uid` | Twelve bytes, **different in each chip**. The address comes from here, and with it the [security of the encryption](security.md#the-nonce) |

## An order that works

1. **Clock and serial port.** Pass each received byte to `app_host_byte` **from the main loop**, never from the interrupt. `arisr info` answers now.
2. **Flash.** Configure a network, cut the power and look at whether `arisr info` still has it.
3. **Radio.** With a network configured, `arisr info` must say `radios 1`. If it says `no radio`, read register `0x42` of the SX1276 by hand: it must return `0x12`. With an SX1262, look at BUSY: it goes down some milliseconds after a reset.
4. **DIO0**, and with it the first message. Antenna on.
5. **Watchdog.** Let it allow for the longest erase of your flash.
6. **Sleep** when `app_poll` returns `true`, until the next interrupt or millisecond.

Three examples: [STM32](https://github.com/aris-radio/firmware-core/blob/main/port/stm32/port_stm32.c), with the library of the maker, [nRF52840](https://github.com/aris-radio/firmware-core/blob/main/port/nrf52/port_nrf52840.c), without any, and [ESP32-S3](https://github.com/aris-radio/firmware-core/tree/main/port/esp32s3), on an operating system.

## Limits

Set `ARISR_MAX_PEERS`, `ARISR_MAX_MSG`, `ARISR_TX_SLOTS`, `ARISR_RX_SLOTS` and `ARISR_AIRQ` for your RAM, in the options of the compiler and **the same for all the files**. The [table](architecture.md#limits) has the two sets that are tested.

## Only the protocol

If you already have your own firmware and radio, take `lib-protoarisr-c` alone. You need `arisr_node_t`, the six functions of [`arisr_ops_t`](architecture.md#one-idea-holds-it-together), and to call `arisr_node_poll` when it asks. The
[example of the simulator](simulator.md#the-simulator-in-thirty-lines) is the smallest program that does so.
