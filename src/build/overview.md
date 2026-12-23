# The map of level 2

You know how to send a message from the terminal. In this level the messages are sent by your programs, and the network is designed rather than improvised.

## The pieces

![Layers: your application, the host driver, the host interface, and inside the module the application, the network layer, the chunks and the radio](../images/layers.svg)

* The **module** is any board with the ARIS firmware. It takes care of the network by itself: discovery, routes, repetitions, encryption, legal limits.
* The **host** is whatever gives it orders: a PC, a Raspberry Pi, an ESP32, your own circuit.
* Between them there is a small public protocol, the [host interface](host-interface.md), the same over serial and over SPI.
* The **driver** speaks that protocol for you. There is one in Python and one in C.

A module needs its host to be configured. After that, a node that only passes messages on needs none.

## What to choose

| Your host | Use |
|---|---|
| A computer or a Raspberry Pi | [Python](python.md), or the `arisr` command in a script |
| A program in C or C++ on Linux, macOS, BSD or Windows | [C](c.md) |
| Arduino, ESP32, another microcontroller | [C over SPI](arduino.md) |
| Another language | [The host interface](host-interface.md): a frame, a CRC and a dozen commands |

## What fits in a message

| | STM32F103 | STM32F411 |
|---|---|---|
| Longest message | 1024 bytes | 2048 bytes |
| Messages being sent at the same time | 2 | 4 |
| Long messages being received at the same time | 2 | 6 |
| Nodes that it remembers | 24 | 64 |

Up to 190 bytes travel in a single transmission. Longer messages are split and joined for you, but each piece costs time on the air. On a channel with 1 % of duty cycle, think in
tens of bytes and not in kilobytes.

## Three kinds of sending

| Kind | Arrives at | You find out | Command line |
|---|---|---|---|
| Broadcast | Whoever hears it, also through relays | No | `arisr send "text"` |
| Reliable | One node, or the first of a list | Yes | `arisr send "text" --to ADDRESS` |
| Urgent | Every node of a list | Yes, when **all** have confirmed | `arisr send "text" --to A --to B --urgent` |

A fourth, through a [courier](roles.md#courier), goes to another network.

## Before you design

Three facts save the most trouble later:

1. **Everybody shares one channel.** What one node transmits, the others cannot. The scarce resource is the [time on the air](regions.md), not the memory or the speed of your code.
2. **"Delivered" means that the module of the other side has it**, not that your program there has read it. If your program must confirm, let it answer with a message. The
   [gate recipe](recipes.md#a-gate-that-only-obeys-some) does so.
3. **The module does not keep messages for you.** What arrives while no program is reading the port is lost. Leave one program running for as long as you want to receive.
