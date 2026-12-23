# Orders from afar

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

A module with two radios does both at once, one [on each radio](../build/configuration.md#a-second-radio). The two layers are two networks, and the program of the
drone sends again in the second what it receives in the first.

## Why 869.525 MHz and not something exotic

It is the only channel of common use in Europe, among those that our chips already reach, with so much allowance. The antenna and the module are the same as always.

* 500 mW against 25 mW: **13 dB** more allowed. In empty space, 4.5 times the distance.
* 10 % against 1 %: 360 seconds an hour instead of 36. Around 700 orders an hour with SF9, instead of 70.

Calculated in empty space, with antennas without gain and 20 dB of margin for what goes wrong:

| | SF7 | SF9 | SF10 |
|---|---|---|---|
| 14 dBm at 868.3 MHz | 23 km | 41 km | 55 km |
| 17 dBm, an SX1276 at 869.525 MHz | 33 km | 58 km | 78 km |
| 20 dBm, an SX1262 at 869.525 MHz | 46 km | 82 km | 110 km |

> [!WARNING]
> These numbers are a ceiling and not a promise. The horizon cuts them first: from an antenna at 2 m to a drone at 50 m, 35 km. From 10 m to 120 m, 58 km. With hills or buildings, much less.
> An SX1276 [only stands 20 dBm for 1 % of the time](../build/regions.md#the-regions). Reaching the 500 mW also needs an amplifier that our boards do not have.

The other candidates: at 169 MHz the signal loses 14 dB less, but the antenna measures 44 cm and there is 1 % of the time. At 433 MHz only 10 mW are allowed. At 8 GHz
[aircraft may not transmit](../build/frequencies.md#space).

## An order

It uses what already exists, so that any ARIS device understands it:

* A message to everybody, [ARIS Data](../build/data.md) of type *order*.
* Signed and numbered: nobody can invent one, nor repeat one recorded yesterday.
* Shared out by the nodes of its network, once each.

The rest is the work of your program, until the module does it by itself:

* Sent three times, with the same identifier, because nobody confirms it. The module delivers the three, so the program has to discard the ones it has already obeyed.
* With an expiry time. "Return" of ten minutes ago can be dangerous.
* Each drone reports its state with its usual messages, and the base sees who heard it. Everybody confirming at once would fill the channel.

Once in each node, and then the order:

```bash
arisr config --region EU869 --sf 9 --power 20
arisr measure --set switch:1=1
```

## Not for flying

> [!CAUTION]
> This link is for **missions**: go, wait, return, change of plan. Never for the sticks, nor as the only way to stop an aircraft. A channel of common use can be busy, and nobody protects it.
> A drone that hears nothing must know what to do by itself. The operator also has to follow the rules of aviation, which are others.

The [recommendation of the CEPT](https://docdb.cept.org/document/845) allows these devices on board aircraft under the same conditions as on the ground, and leaves aviation safety to its own authorities.

## The road

Each step is useful without the next:

1. The region `EU869` and a profile for each radio, from version 2.4.
2. Passing an order from one network to the other in the module, without a program.
3. Expiry and repetition of an order, in the specification first.
4. A swarm in the simulator: how many drones receive the order, and how long it takes.
5. Measurements, first on the ground and with two nodes.

[State of each part](../status.md)
