# Building your first two nodes

Until the ARIS boards exist, two nodes can be made with a cheap board called **Blue Pill** and a radio module. It is an afternoon of work.
You need to solder, or to have a friend who does.

> [!NOTE]
> The firmware has run in an emulator and never on a real board. You would be among the first. If something fails, it may not be your fault, and
> [telling us](#what-to-write-down) helps everybody.

## What to buy, for two nodes

| Quantity | Part | Notes |
|---|---|---|
| 2 | "Blue Pill" board, with the chip STM32F103C8 | The one with a crystal marked 8.000 |
| 2 | Radio module with an **SX1276**, for your band, such as RFM95W-868S2 | The easiest to wire. For an SX1262 see [below](#with-an-sx1262). An LLCC68 has not been tried |
| 2 | Antenna for that band | A 433 MHz antenna is not good for 868 MHz |
| 2 | USB to serial adapter **at 3.3 V** | It is how the computer talks. The USB connector of the board only gives power |
| 1 | ST-Link V2 | Loads the firmware. One is enough for all |
| 2 of each | Capacitors of 100 nF and 10 µF | Between 3.3 V and GND, next to the radio |

> [!WARNING]
> **About the "Black Pill" (STM32F411CE).** It has its own firmware, `firmware-stm32f4xx`, and the same wiring. Read the metal can of its crystal: if it says
> 25.000, load the file with `crystal25` in its name, and if it says 8.000, the other one. With the wrong one the serial port shows nothing that makes sense.

## Wiring

![Wiring between the radio, the Blue Pill, the serial adapter and the ST-Link](../images/wiring.svg)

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

Check each line twice, with this list:

- [ ] The radio takes 3.3 V, **never 5 V**.
- [ ] The adapter is set to 3.3 V. Many have a small jumper.
- [ ] RX of the adapter goes to PA9 and TX to PA10. One talks where the other listens.
- [ ] The GND of everything is joined.
- [ ] The wires of the radio are shorter than 10 cm.
- [ ] Each board gets power from one source only: its USB **or** the adapter, not both.
- [ ] **The antenna is on.**

### With an SX1262

It works from version 2.3 of the firmware, **tested in an emulator only**. Until 2.3 is among the releases, you have to build it yourself. The firmware finds out which chip
there is: you configure nothing. The wires are the same, except these two:

| Radio | Board |
|---|---|
| DIO1, instead of DIO0 | PB0 |
| **BUSY** | PB5 |

A node with an SX1262 and another with an SX1276 can talk to each other.

Read the page of the module before you buy it:

* It must move its antenna switch by itself, from DIO2. If it has pins called RXEN and TXEN, it needs a signal that the firmware does not give yet.
* If it has a TCXO, it must work at 1.8 V and take its supply from DIO3.

Two optional extras: an LED with its resistor from PB8 to GND lights when the node transmits, and one from PB9 to GND when it receives. A push button between PA0 and
GND sends a test message. It will be useful in [the mailbox](mailbox.md).

## Loading the firmware

The firmware is one file, and you load it once into each board.

1. Download the file ending in `.hex` from the
   [releases of firmware-stm32f1xx](https://github.com/aris-radio/firmware-stm32f1xx/releases). Take the newest: it is called
   `arisr-stm32f103-` and the version.
2. Install [STM32CubeProgrammer](https://www.st.com/en/development-tools/stm32cubeprog.html), the free program of the maker of the chip.
3. Connect the ST-Link to the four pins at the end of the board: SWDIO, SWCLK and GND. The fourth, 3.3 V, is only needed if the board has no other power.
4. Open the program, choose *ST-LINK*, connect, open the `.hex` file and press *Download*.
5. Disconnect the ST-Link and give the board power again.

If you like the terminal, this does the same after building the firmware yourself. It needs the compiler `arm-none-eabi-gcc` and `st-flash`:

```bash
git clone https://github.com/aris-radio/firmware-stm32f1xx.git
cd firmware-stm32f1xx
./BUILD.sh
./FLASH.sh swd
```

<div class="see">

The light of the board (PC13, green on most) flashes **twice a second**. It means: I work, and I do not know my network yet. That is right.

</div>

If it does not flash, look at [When it does not work](not-working.md).

## What to write down

A real test is the most valuable thing that anybody can give to this project today. Write down:

* board and radio, antenna and its height,
* region, SF and power,
* distance, whether both see each other, and the weather,
* the CSV files of `arisr range`, if you [measured](../build/measuring.md),
* `arisr info` and `arisr stats` of both nodes.

Open an issue in [documentation](https://github.com/aris-radio/documentation/issues), also if it went badly. A failure explained is worth as
much as a record. Leave out keys, and exact places that you do not want to publish.

### After the first message

Four tests that nobody has done yet, from easy to hard:

1. Three nodes, with the ends out of reach of each other. The message must arrive [through the one in the middle](third-node.md).
2. One night running. Look at `failed`, `auth_fail` and `dropped` in `arisr stats` in the morning.
3. Cut the power while it sends, many times. It must start again and be heard.
4. The [SPI port](../build/arduino.md), which could not be emulated.

Next: [installing the tool](install.md).
