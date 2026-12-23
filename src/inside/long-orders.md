# Orders from afar

> [!IMPORTANT]
> **This is a proposal.** The parts marked *today* exist and have been tested in an emulator. The rest is not programmed, and nothing here has been measured on the air.

ARIS was born from this problem: telling one thing to a whole swarm of drones at once. Here is how to do it from as far as possible. The trick is to give up everything else: **few bytes, few times, in one
direction**.

## Two layers

| | Order | Sharing out |
|---|---|---|
| From, to | The base, to whoever hears it | Drone to drone |
| Radio | LoRa, SF9 or SF10 | FSK50 |
| Channel | **869.525 MHz**: 500 mW, 10 % of the time | 868.3 MHz: 25 mW, 1 % |
| Time on air of an order of 16 bytes | 0.45 s with SF9 | 14 ms |
| Why | It reaches far | It is 30 times shorter |

It is enough that **one** drone hears the base. It repeats the order to the others, and each one repeats it once.

## Why 869.525 MHz and not something exotic

It is the only channel of common use in Europe, among those that our chips already reach, with so much allowance. The antenna and the module are the same as always.

* 500 mW against 25 mW: **13 dB** more allowed. In empty space, 4.5 times the distance.
* 10 % against 1 %: 360 seconds an hour instead of 36. Around 700 orders an hour with SF9, instead of 70.

Calculated in empty space, with antennas without gain and 20 dB of margin for what goes wrong:

| | SF7 | SF9 | SF10 |
|---|---|---|---|
| Today: 14 dBm at 868.3 MHz | 23 km | 41 km | 55 km |
| 20 dBm, what a common module gives, at 869.525 MHz | 46 km | 82 km | 110 km |

> [!WARNING]
> These numbers are a ceiling and not a promise. The horizon cuts them first: from an antenna at 2 m to a drone at 50 m, 35 km. From 10 m to 120 m, 58 km. With hills or buildings, much less.
> Reaching the 500 mW also needs an amplifier that our boards do not have.

The other candidates: at 169 MHz the signal loses 14 dB less, but the antenna measures 44 cm and there is 1 % of the time. At 433 MHz only 10 mW are allowed. At 8 GHz
[aircraft may not transmit](../build/frequencies.md#space).

## An order

It uses what already exists, so that any ARIS device understands it:

* A message to everybody, [ARIS Data](../build/data.md) of type *order*. *Today.*
* Signed and numbered: nobody can invent one, nor repeat one recorded yesterday. *Today.*
* Shared out by the nodes themselves, once each. *Today, on a single radio profile.*
* Sent three times, with the same identifier, because nobody confirms it. *Missing: today they would be three orders.*
* With an expiry time. "Return" of ten minutes ago can be dangerous. *Missing.*
* Each drone reports its state with its usual messages, and the base sees who heard it. Everybody confirming at once would fill the channel. *Missing.*

**Today** the nearest thing, on one channel, is:

```bash
arisr measure --set switch:1=1
```

That goes out at 868.3 MHz. `--freq-a 869525000` moves the network to the other channel, but the firmware goes on applying the 14 dBm and the 1 % of `EU868`.

## Not for flying

> [!CAUTION]
> This link is for **missions**: go, wait, return, change of plan. Never for the sticks, nor as the only way to stop an aircraft. A channel of common use can be busy, and nobody protects it.
> A drone that hears nothing must know what to do by itself. The operator also has to follow the rules of aviation, which are others.

The [recommendation of the CEPT](https://docdb.cept.org/document/845) allows these devices on board aircraft under the same conditions as on the ground, and leaves aviation safety to its own authorities.

## What has to be programmed

In this order, and each step is useful without the next:

1. **A region `EU869`**: 869.525 MHz, 10 %, up to 27 dBm ERP. Added at the end of the list, so that no number changes its meaning.
2. **A profile for each radio.** Today both radios of a module use the same one. With this, a drone hears orders by LoRa on one radio and talks by FSK50 on the other.
3. **Expiry and repetition** of an order, in the specification first.
4. **A swarm in the simulator**: how many drones receive the order, and how long it takes.
5. **Measuring it**, first on the ground and with two nodes.
