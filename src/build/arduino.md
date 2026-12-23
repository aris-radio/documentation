# Arduino, ESP32 and SPI

An Arduino or an ESP32 may talk to a module over SPI. It leaves the serial port free, and it is faster than 115200 baud.

> [!WARNING]
> The SPI port is the least tested part of the project. The emulator has no SPI in slave mode, so this has been checked by unit tests of the framing and by reading
> the code, **never running**. If you try it, tell us how it went. If you need something certain, use the serial port.

## Wiring

| Module | Pin | Uno | ESP32 |
|---|---|---|---|
| HOST_NSS | PB12 | 10 | 5 |
| HOST_SCK | PB13 | 13 | 18 |
| HOST_MISO | PB14 | 12 | 19 |
| HOST_MOSI | PB15 | 11 | 23 |
| HOST_IRQ | PB10 | 2 | 4 |
| GND | GND | GND | GND |

The module works at 3.3 V. An ESP32 does too. An Uno works at 5 V and needs a **level shifter** in between.

## The sketch

It is in [`examples/arduino_spi`](https://github.com/aris-radio/lib-arisr-c/tree/main/examples/arduino_spi). Copy `arisr.h` and `arisr.c` next to it, open it in the Arduino IDE, choose your
board and upload it. On a chip with 2 KB of RAM, such as that of the Uno, the driver must be compiled with `-DARISR_HOST_MAX=256`.

The module needs a network. The sketch does not give it one, so [configure it](configuration.md) first over the serial port.

<div class="see">

In the serial monitor, at 115200 baud, `module found`. After that, each message that arrives. Every minute it says `hello from Arduino` to everybody.

If it says `no answer: check the wiring`, look at HOST_IRQ first: without it, the sketch believes that the module never has anything to say.

</div>

## How SPI is used here

SPI was made for a master who asks and a slave who answers at once. A radio module does not work like that: messages come when they come. So the bus is treated as **two independent
streams of bytes**, the same bytes that would travel over a serial port.

* Mode 0, up to 1 MHz, most significant bit first.
* When the module has something to say, it raises **HOST_IRQ**. While it is high, send zeros and keep what comes back.
* When it has nothing to say, the module sends `0x00`. They are filler, between frames.
* When you send, look at what comes back at the same time: it may be the beginning of a report. The sketch keeps it in `early`.
* HOST_NSS may stay low for as long as you like. It does not mark the frames. Their own [format](host-interface.md) does.

> [!NOTE]
> A module answers through the port by which the last order came. If you configure it over the serial port and then listen over SPI, send any order over SPI first. The sketch does so with `arisr_get_info`.

## A small microcontroller as host

* **RAM.** `ARISR_HOST_MAX` of 256 leaves messages of up to about 230 bytes, and `arisr_t` in a little over 300.
* **Do not stop attending.** Call `arisr_poll` often. If the host does not read, the module discards whole reports once its memory is full. It never cuts one in half.
* **No clock.** Read what it means [for the keys](keys.md#the-counter-and-the-clock).
