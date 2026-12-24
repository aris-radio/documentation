# Designing a compatible board

You may build an ARIS module, for yourself or to sell, without asking anybody. This page says what must be respected so that the firmware works without changes.

> [!CAUTION]
> Build few, and measure them, before you make many. How far each of our designs has come is in [State of each part](../status.md).

## Where to start

| Start from | If you want |
|---|---|
| The family (Nano, Mini, Classic and Edu, in the [`hardware`](https://github.com/aris-radio/hardware) repository) | The easy way: a ready-made radio module, with its matching already done |
| [hardware-stm32f4xx](https://github.com/aris-radio/hardware-stm32f4xx) | The radio built from discrete parts. Cheaper in quantity, and it needs radio instruments |
| A sheet of paper | Your own shape, with the pin map below |

All of them have the licence CERN-OHL-S-2.0. In short: use them, change them and sell them, and if you distribute what you have changed, publish its sources with the same licence. The text of the licence is what counts.

## The pin map

Do not change it, and you will use the published binaries, with their updates.

| Function | Pin | Function | Pin |
|---|---|---|---|
| Radio 1: NSS, RESET, DIO0 (SX1276) or DIO1 (SX1262) | PA4, PA3, PB0 | Host over SPI: NSS, SCK, MISO, MOSI | PB12, PB13, PB14, PB15 |
| Radio 1: BUSY, only with an SX1262 | PB5 | HOST_IRQ | PB10 |
| Radio 2, an SX1276: NSS, RESET, DIO0 | PA2, PA1, PB1 | | |
| SCK, MISO, MOSI of both radios | PA5, PA6, PA7 | Serial TX, RX | PA9, PA10 |
| Status light, active low | PC13 | TX, RX lights, active high | PB8, PB9 |
| Button to GND | PA0 | SWDIO, SWCLK | PA13, PA14 |

The microcontroller: STM32F411CEU6 with a crystal of **8 MHz**. With another one, build the firmware with its value (`make HSE=25`): otherwise the serial port and all the times would be wrong.

## The radio slot

The connector for a second radio, or for another kind of radio in the future: 2 × 5 pins, 2.54 mm. The same in the family and in hardware-stm32f4xx:

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | 3.3 V | 2 | GND |
| 3 | SCK | 4 | MISO |
| 5 | MOSI | 6 | NSS |
| 7 | RESET | 8 | DIO0 |
| 9 | SCL (I2C) | 10 | SDA (I2C) |

With an SX1276 in the slot, the module gains its second network: a [courier](../build/roles.md#courier) with one radio on each side.

## Supply

* 3.3 V clean and with reserve. At 20 dBm, an SX1276 takes some 120 mA in pulses, and at 14 dBm less.
* 10 µF and 100 nF next to the radio.
* The voltage must not fall in a transmission. It is the most common cause of a module that works at low power and restarts at high power.

## Antenna

* A line of 50 Ω from the radio to the connector, calculated for **your** stack of layers. Short, over an unbroken ground plane, with vias at its sides.
* Nothing under or beside the antenna: neither copper, nor battery, nor screws, nor the metal of the box.
* A U.FL connector bears few connections, about thirty. For something that is plugged and unplugged, SMA.
* Mark the band on the board or on its bag. An 868/915 antenna and a 433 one look the same.

## Before saying that it works

- [ ] 3.3 V correct before soldering the radio, or with it disconnected
- [ ] `arisr info` answers, with a different address on each unit
- [ ] After giving it a network, `radios 1` and the state `running`
- [ ] The configuration survives a power cut
- [ ] With a 50 Ω load or an analyser, power and harmonics measured at 2, 14 and 20 dBm
- [ ] Messages in both directions with another module, over an hour, without `failed`
- [ ] Consumption measured, receiving and transmitting

## Selling it

Whoever puts a radio device on the market is responsible for its conformity: CE with the radio directive in Europe, FCC in the United States, and others. A pre-certified radio module helps, and does not exempt the whole product. That the design is free does not change it, and this project
**has no certification** to lend you.

The name and the logo are another matter: see [Compliance](compliance.md). If you make one of our boards and it is not verified, take the logo off.
