# Regions and duty cycle

The radio is shared by law. Each region says on which frequency, how loud, and for how long. The firmware brings a channel for each of these.

> [!IMPORTANT]
> This table is a starting point and not legal advice. Rules change, and depend on the country and on the antenna. Whoever operates the device must check
> those in force.

## The regions

| Region | Frequency (MHz) | Bandwidth (kHz) | Power limit (dBm) | Duty cycle |
|---|---|---|---|---|
| `EU868` | 868.3 | 125 | 14 | 1 % |
| `EU433` | 433.575 | 125 | 10 | 10 % |
| `US915` | 914.2 | 500 | 20 | none |
| `AU915` | 921.4 | 500 | 20 | none |
| `AS923` | 923.2 | 125 | 13 | 1 %, 400 ms per transmission |
| `IN865` | 865.4025 | 125 | 20 | none |
| `KR920` | 922.1 | 125 | 10 | none, listen before talk |
| `EU869` | 869.525 | 125 | 27 | 10 %. From firmware 2.4. For [orders from afar](../inside/long-orders.md) |

The limit is of radiated power (EIRP), and the firmware assumes an antenna without gain. If yours has, say, 5 dBi, take those 5 off with `--power`.

The power is the lowest of three: that of `--power`, which is 14 if you say nothing, that of the region, and what the chip stands. An SX1276 only stands 20 dBm for 1 % of the time, so where more is allowed
the firmware leaves it at 17. An SX1262 has no such limit.

> [!WARNING]
> In `AS923`, the 400 ms per transmission are a limit that the firmware respects by accepting only SF7, with which even a full chunk takes 384 ms, or FSK50.
> With a higher SF the configuration is refused.

## Time on air

It depends on the size, the SF and the bandwidth. For a chunk with 16 bytes of yours, and for a full one with 190:

| SF | 16 bytes, 125 kHz | 190 bytes, 125 kHz | 16 bytes, 500 kHz | 190 bytes, 500 kHz | Lowest SNR |
|---|---|---|---|---|---|
| 7 | 0.14 s | 0.38 s | 0.04 s | 0.10 s | −7.5 dB |
| 8 | 0.25 s | 0.68 s | 0.06 s | 0.17 s | −10 dB |
| 9 | 0.45 s | 1.21 s | 0.11 s | 0.30 s | −12.5 dB |
| 10 | 0.82 s | 2.17 s | 0.21 s | 0.54 s | −15 dB |
| 11 | 1.72 s | 4.84 s | 0.37 s | 1.01 s | −17.5 dB |
| 12 | 3.29 s | 8.69 s | 0.70 s | 1.85 s | −20 dB |

These values are calculated with the formula of the maker of the radio. Two things to see in them:

* **Each step of SF almost doubles the time**, and gains 2.5 dB.
* **Being brief helps less than it seems.** Addresses, counter and seal take 60 bytes even if you say one letter. Better one message with six readings than six messages.

## What 1 % means

36 seconds of transmission in each hour, for each node. The firmware counts, and never goes over: a node that starts has a tenth of an hour's allowance to spend at once, and from there on it recovers at
90 % of the legal rate. With SF11 and SF12 it can spend at once one long chunk, up to 9 seconds, and recovers more slowly. If you ask for more, the message **waits in the module**. It is not refused. That is why a program that sends too much does not see errors: it sees messages
that take longer and longer.

The module does not remember what it spent before a restart: it has again that tenth to spend at once. Do not restart it every few minutes, for example to save battery.

A node spends its time on three things: its HELLOs, which never take more than half; your messages; and those that it passes on for others. This is how often you can send 16 bytes without falling
behind, counting on the other half:

| SF | One message, at the earliest every |
|---|---|
| 7 | 30 s |
| 9 | 100 s |
| 10 | 3 min |
| 12 | 12 min |

A relay in the middle pays for everybody. If ten nodes send through it, it is the relay that runs out first.

<div class="try">

You want to read 20 sensors in EU868 at SF9, all through the same relay, 16 bytes each. How often may each one send?

*The relay forwards the 20 messages, 0.45 s each, and the 20 acknowledgements, 0.37 s each: 16.4 s in each round. It has some 18 s an hour for them. So: once an hour. At SF7 it would be 5 s in each round, and about every 17 minutes.*

</div>

## Another frequency

*Which bands there are, whether one can be yours, and what about space: [Frequencies](frequencies.md).*

`--freq-a` and `--freq-b` accept anything that the chip can do, from 137 to 1020 MHz. The firmware **does not check** whether it is allowed, and it goes on applying the power and the duty cycle of the region. Two uses that make sense:

* Two networks in the same place, each on its own frequency, so as not to disturb each other.
* A courier with two radios, each on that of its network.
