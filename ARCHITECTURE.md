# Architecture

```
  application
      |  C or Python                                    lib-arisr-c
      |  USB serial or SPI (host interface)
  +---+--------------------- module -------------------------------+
  |   firmware-stm32f1xx / firmware-stm32f4xx   vendor code, build  |
  |   firmware-core      host, storage, SX1276 driver, supervision  |
  |   lib-protoarisr-c   network, chunks, cryptography              |
  +---+--------------------------------------------- hardware-stm32f4xx
      |  LoRa
  other modules
```

| Repository | Depends on |
|---|---|
| [lib-protoarisr-c](https://github.com/aris-radio/lib-protoarisr-c) | Nothing. No dynamic memory in version 3, no operating system |
| [firmware-core](https://github.com/aris-radio/firmware-core) | lib-protoarisr-c |
| [firmware-stm32f1xx](https://github.com/aris-radio/firmware-stm32f1xx), [firmware-stm32f4xx](https://github.com/aris-radio/firmware-stm32f4xx) | firmware-core |
| [lib-arisr-c](https://github.com/aris-radio/lib-arisr-c) | Nothing |
| [hardware-stm32f4xx](https://github.com/aris-radio/hardware-stm32f4xx) | KiCad 8 |
| [arisr-live](https://github.com/aris-radio/arisr-live) | lib-protoarisr-c, hardware-stm32f4xx |

The network layer receives everything from outside: time, random numbers, radio, storage. That is why the same code runs in the
module, in the tests, in the simulator and in the web page.

## Two modules talking

Clone `lib-protoarisr-c`, `firmware-core` and the firmware of your board next to each other, then:

```bash
cd firmware-stm32f4xx && make && ./FLASH.sh swd
```

With `lib-arisr-c`, the same network and key in both modules:

```bash
pip install ./lib-arisr-c/python
arisr keygen
arisr --port /dev/ttyUSB0 config --net-a ARIS --region EU868
arisr --port /dev/ttyUSB1 config --net-a ARIS --region EU868
arisr --port /dev/ttyUSB1 listen
arisr --port /dev/ttyUSB0 send "hello"
```

`config` asks for the key, so that it does not stay in the history of the terminal. `send --to <address>` waits for the acknowledgement.

Connect an antenna first: transmitting without one can destroy the radio.

## Limits

| | STM32F103 | STM32F411 |
|---|---|---|
| Longest message | 1024 bytes | 2048 bytes |
| Neighbours and routes | 24 | 64 |
| Program / RAM | 33 KB / 18 KB | 34 KB / 49 KB |

All the nodes share a channel. In a band with 1 % of duty cycle, count on one message every 30 seconds or so for a network of 60
nodes with several hops.
