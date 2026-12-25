# Architecture

![Layers: your application, the host driver, the host interface, and inside the module the application, the network layer, the chunks and the radio](../images/layers.svg)

## The repositories

| Repository | What it holds | Depends on |
|---|---|---|
| [lib-protoarisr-c](https://github.com/aris-radio/lib-protoarisr-c) | The protocol: chunks, cryptography, network, regions, simulator | Nothing. No dynamic memory in version 3, no operating system |
| [firmware-core](https://github.com/aris-radio/firmware-core) | What every module shares: host interface, storage, drivers of the SX1276 and SX1262, supervision, ports for STM32, nRF52840 and ESP32-S3, emulation | lib-protoarisr-c |
| [firmware-stm32f1xx](https://github.com/aris-radio/firmware-stm32f1xx), [firmware-stm32f4xx](https://github.com/aris-radio/firmware-stm32f4xx), [firmware-nrf52](https://github.com/aris-radio/firmware-nrf52), [firmware-esp32](https://github.com/aris-radio/firmware-esp32) | Files of the chip maker, memory layout, limits | firmware-core |
| [lib-arisr-c](https://github.com/aris-radio/lib-arisr-c) | The side of the host, in C and Python, and the `arisr` command | Nothing (Python: pyserial) |
| [hardware-stm32f4xx](https://github.com/aris-radio/hardware-stm32f4xx) | Reference board with the radio built from discrete parts | KiCad 8 |
| [arisr-live](https://github.com/aris-radio/arisr-live) | The network in a web page | lib-protoarisr-c, hardware-stm32f4xx |

## One idea holds it together

**The network layer receives everything from outside**: the time, the random numbers, the radio and the storage. It never reads a clock and never touches a pin. It is one structure and a few functions:

```c
ARISR_ERR arisr_node_init(arisr_node_t *n, const arisr_node_cfg_t *cfg, const arisr_ops_t *ops, void *ctx,
                          uint32_t counter, uint32_t now);
void      arisr_node_rx(arisr_node_t *n, uint8_t *buf, size_t len, int16_t rssi, int8_t snr, uint32_t now);
void      arisr_node_tx_done(arisr_node_t *n, uint32_t now);
uint32_t  arisr_node_poll(arisr_node_t *n, uint32_t now);
```

That is why the same code runs in the module, in the tests, in the simulator and in the web page. A day of network is simulated in seconds because `now` is just a number.

What the network asks for in return is in `arisr_ops_t`:

| Function | Contract |
|---|---|
| `radio_send` | Start to transmit these bytes. `false` if the radio cannot now |
| `channel_busy` | Optional. Is somebody speaking? |
| `random` | For waiting times. **Not** for keys |
| `reserve_counters` | Store this number so that it survives a power cut, and only then return `true`. All the security of the encryption rests on this |
| `on_message` | A message for the user |
| `on_event` | Optional. What happens inside: the simulator and the lights live on it |

Nothing is reentrant. Everything is called from the same loop, and never from an interrupt.

## A message, from one end to the other

1. The application calls `m.send(…)`. The driver writes a [frame](../build/host-interface.md).
2. In the module, the interrupt of the serial port only stores bytes. The main loop puts them together and checks the CRC (`arisr_host.c`).
3. `arisr_app.c` calls `arisr_node_send`, which copies the message to a free slot, takes a counter and returns a handle. The host receives it at once.
4. In the next `poll`, the network layer looks up the route, `arisr_frame_encode` builds and encrypts the chunk, and it goes to the queue of the air.
5. When the duty cycle allows it and the channel is free, `sx127x_send` loads the radio.
6. DIO0 goes up at the end. `arisr_node_tx_done` starts the clock of the acknowledgement.
7. At the other end DIO0 goes up too. `arisr_node_rx` checks, decrypts, looks at the counter and delivers. The acknowledgement leaves.
8. The acknowledgement arrives. The application of the origin gets a `Result`, with the handle of step 3.

## Interrupts

There are two, serial and SPI, and all they do is move bytes to and from a ring. The radio needs none: DIO0 is read in the main loop, which wakes at least once per millisecond. It is slower than an interrupt, and it makes a whole class of
faults impossible.

A watchdog restarts the module if the loop stops for some 26 seconds. That long, because erasing a sector of flash of the STM32F411 can take seconds.

## Storage

Two pages of flash, used in turns as a log (`arisr_store.c`). A record is written after the last one. When the page is full, what is in force is copied to the other. Each record has a CRC, and each page a generation number that is only
valid once it is complete. The tests cut the power after **every byte** written and check that the module starts with the old value or with the new one, and never with rubbish.

Two things are stored: the configuration and the limit of the counters. The limit goes up in blocks of 1024, so that one write covers a thousand chunks.

## Limits

| | STM32F103 | STM32F411 |
|---|---|---|
| Longest message | 1024 bytes | 2048 bytes |
| Neighbours and routes | 24 | 64 |
| Messages being sent, being received | 2, 2 | 4, 6 |
| Queue of the air | 6 chunks | 12 chunks |
| Program / RAM used | 33 KB / 18 KB | 34 KB / 49 KB |
| RAM in the chip | 20 KB | 128 KB |

They are constants of compilation: `ARISR_MAX_PEERS`, `ARISR_MAX_MSG`, `ARISR_TX_SLOTS`, `ARISR_RX_SLOTS`, `ARISR_AIRQ`.

> [!WARNING]
> They change the size of `arisr_node_t`. **All** the files of a program must be compiled with the same values. If not, each one believes that the fields are in a different place, and nothing warns you.

## Building everything

Clone the libraries next to the firmware:

```bash
git clone https://github.com/aris-radio/lib-protoarisr-c.git
git clone https://github.com/aris-radio/firmware-core.git
git clone https://github.com/aris-radio/firmware-stm32f4xx.git
cd firmware-stm32f4xx && make
```

If they are not there, `lib/configure.sh` downloads them inside `lib/`. `./BUILD.sh docker` builds with nothing installed except Docker.
