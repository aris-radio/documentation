# The parts of a kit

One device of the network is called a **node**. This is a node on your table:

![A computer, a USB cable, a board with a microcontroller and a radio, and an antenna](../images/kit.svg)

## The board

A board carries two important chips.

* The **microcontroller** is a very small computer. It runs one program, the ARIS **firmware**, from the moment it gets power. It has no
  screen and no keyboard.
* The **radio** turns numbers into waves and waves into numbers. ARIS works with two: **SX1276** and, from version 2.3, **SX1262**.

It also has a few lights, called LEDs, which tell you [how it is](lights.md).

## The antenna

The antenna is not an accessory. The radio pushes energy out, and without an antenna that energy has nowhere to go and can
burn the radio. It has [a page of its own](antenna.md), and it is short.

## The cable

A USB cable gives power to the board and, on boards that have USB data, lets the computer talk to it. Many cheap cables only charge.
If the computer does not notice the board, try another cable before anything else.

## The computer

You need a computer to give the board its network and its key, once. After that, the node works alone: it finds the others and passes
messages on with nothing but power.

You keep a computer connected only where you want to read the messages or send them. A Raspberry Pi is enough.

## How many nodes?

| Nodes | What you can do |
|---|---|
| 1 | Learn the commands. It has nobody to talk to |
| 2 | Send and receive, measure distance. **The minimum to start** |
| 3 | See a message jump, which is where the fun begins |

> [!IMPORTANT]
> There is no kit on sale today. The boards of the ARIS family are designed and have not been built yet. You can follow this level
> [in your browser](simulator.md), or [build two nodes yourself](first-boards.md) with common parts from any electronics shop.

Next: [choosing a board](boards.md).
