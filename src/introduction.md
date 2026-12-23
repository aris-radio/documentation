# Introduction

ARIS is an open standard that lets small devices talk to each other by radio. No Internet, no SIM card, no operator and no
central box: each device speaks directly to the others, and when two of them are too far apart, one in the middle passes the
message on.

It is free to use and free to implement. The specification, the firmware, the boards and this book are public. Who is behind it, who can use it or manufacture, and what will be sold: [What ARIS Radio is](about.md).

## The problem

Imagine a farm with a water tank, a gate and a greenhouse, each with a device from a different maker. Today each one probably
brings its own radio, its own box connected to the Internet and its own application. If the Internet fails, or a maker closes, the
tank cannot tell the pump that it is empty, although both are in the same field.

ARIS solves that part: a common way to find each other, to pass messages on, to know whether they arrived and to keep them
secret. And for measurements there is a common format, [ARIS Data](build/data.md), so that a temperature means the same
whoever made the thermometer.

## What you can build

* A sensor in a mailbox, a well or a beehive, out of reach of the WiFi.
* A network over a farm, a campsite or a mountain hut, where the nodes themselves extend the range.
* An alarm that several people must confirm.
* Messages between two villages with no radio contact, carried by a vehicle that travels between them. This is called a
  [courier](build/roles.md#courier).
* A product of your own that others can talk to, because the way of talking is public.

What ARIS is **not** for: voice, video, photos or anything that needs an answer in milliseconds. A message is short text or a few numbers, and
crossing several nodes takes from half a second to several seconds.

## How far along the project is

You should know this before spending time or money.

| Part | State |
|---|---|
| Protocol and network | Work in unit tests and in simulated networks of up to 100 nodes |
| Firmware | Published as a pre-release. The real program runs in an emulator, two boards at a time |
| Boards | Designed and checked by software. **None has ever been built**, and none is on sale |
| Real radio | **Nobody has measured a real link yet**. You could be the first |
| Certification | None (CE, FCC or any other) |

So this book never promises a distance or a battery life. Where a number comes from a calculation or a simulation, it says so.

## Which path to take

<div class="doors">
<a href="start/message.md"><strong>Level 1: Start here</strong>You have never touched a radio, or a terminal. We go step by step, and you can follow in your browser without buying anything.</a>
<a href="build/overview.md"><strong>Level 2: Build with ARIS</strong>You make things. Python, C, Arduino, planning a network, keys and recipes to copy.</a>
<a href="inside/protocol.md"><strong>Level 3: Inside ARIS</strong>You want every bit: the specification, the algorithm, the security model, porting, and boards of your own.</a>
</div>

The levels build on each other, but you may jump. If a word is new, look it up in [Words explained](start/glossary.md).

## How to read this book

Commands are shown like this. Type what is there and press Enter:

```bash
arisr info
```

<div class="see">

After most commands you will find a box like this one, with the answer. Yours will have other addresses and numbers.

</div>

<div class="try">

And boxes like this one have a small exercise. Skip them if you are in a hurry. Do them if you want to remember.

</div>

The search box is behind the magnifying glass, or press `S`. The arrows at the sides, or the arrow keys, turn the page.
Something wrong or unclear? The pencil at the top of each page opens it for correction.
