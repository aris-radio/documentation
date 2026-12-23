# Measuring a link

`arisr range` sends messages to another node and counts what they cost. With it you decide where a node goes.

```bash
arisr --port /dev/ttyUSB0 range --to 46:c7:cc:09:33:2e --count 20 --interval 30 --csv place-1-sf7.csv
```

<div class="see">

```text
  1 ok     0.27 s  transmissions=1  rssi=-60 snr=9
  2 ok     0.27 s  transmissions=1  rssi=-60 snr=9
  3 ok     0.27 s  transmissions=1  rssi=-60 snr=9

3 of 3 delivered, 3 at the first try, 3 transmissions
median 0.27 s, mean RSSI -60 dBm, SNR mean 9.0 dB, lowest 9 dB
```

(This one is from the emulator, with `--count 3`. The signal is that of the model.)

</div>

## What to look at

**Not at how many arrive.** The protocol repeats what is lost, so that a terrible link also says "20 of 20". Look at the **transmissions**.

| 20 messages took | The link is |
|---|---|
| 20 to 22 transmissions | Good |
| 23 to 30 | Usable. Look for something better if it is an important one |
| 40 or more | At the edge. It will fail on the first bad day |

Then, at the lowest SNR. Compare it with [the limit of the SF](regions.md#time-on-air): −7.5 dB at SF7. You want at least 6 dB of margin, better 10, because rain, leaves and a parked van also count.

`relayed` in a line means that the answer came through another node. Then you are not measuring this link. Switch the others off, or give them `--relay 0`, while you measure.

## The interval matters

In a region with a duty cycle, the module makes the messages wait when it has no allowance left, and the times stop meaning anything. With 16 bytes in `EU868`:

| SF | `--interval`, at least |
|---|---|
| 7 | 30 |
| 9 | 100 |
| 10 | 180 |
| 12 | 720 |

For a short burst of twenty at SF7 you may go faster: the first 3.6 seconds of transmission in total are free of waiting. Over SF10, also `--hello-s 600` in both.

## A method for a morning

1. One node stays still, in its definitive place, with its definitive antenna.
2. With the other and a laptop, go to the first candidate place. Antenna at its definitive height, and not in your hand.
3. `arisr peers` first. If the other does not appear in two minutes, do not waste time.
4. `arisr range`, with a different CSV for each place and SF.
5. Write down in a notebook: place, height, weather and what there is in between.
6. Repeat the best place on another day.

The CSV has one line for each message: `n,time,ok,seconds,transmissions,rssi,snr,relayed`. If you use the same file twice, it adds to the end.

If you publish it, it will be the first measurement of ARIS on real radio. [How to tell us](../start/first-boards.md#what-to-write-down).

## From Python

```python
from arisr import Module
from arisr.survey import summary, survey

with Module("/dev/ttyUSB0") as m:
    samples = list(survey(m, "46:c7:cc:09:33:2e", count=20, interval=30))
print(summary(samples))
```

`survey` gives a sample at a time, so that you can draw it live. While it measures, other messages that arrive are discarded.

## Watching the air

```bash
arisr --port /dev/ttyUSB0 monitor
```

<div class="see">

```text
rx radio=0 rssi=-60 snr=9 415249535c6d646e300002a7b2abfe75…
tx radio=0 rssi=0 snr=0 415249535c6d646e300200a746c7cc09…
```

Every chunk that comes in (`rx`) and goes out (`tx`), byte by byte. `41524953` is `ARIS`, the name of the network. The rest is taken apart in [Test vectors](../inside/test-vectors.md).

</div>
