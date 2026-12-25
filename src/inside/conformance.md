# The conformance examination

You have written your own implementation, or made a device with one. Does it speak ARIS? This program answers, rule by rule.

It plays the part of several nodes at once. It talks with your device, sends it good chunks, broken ones, old ones and forged ones, keeps silent when it should not, and looks at everything that your device transmits.
It does not share a line with our library: it is written from [the specification](protocol.md), and has its own cryptography.

[The test vectors](test-vectors.md) tell you if your bytes are right. This tells you if the **behaviour** is.

## See it work

With a compiler, Python 3.8 and the two repositories in the same folder, the examination of our own library:

```bash
git clone https://github.com/aris-radio/documentation.git
git clone https://github.com/aris-radio/lib-protoarisr-c.git
make -C lib-protoarisr-c/test conformance
```

<div class="see">

```text
ok    7        acknowledges a message and delivers it once, also when it is repeated
ok    2.4, 4   refuses it also with both CRC corrected: signature and tag
ok    6        does not forward with TTL 1
...
34 correct, 0 wrong, 0 warnings, 1 not tested
```

The number is the section of the specification where the rule is. It does it twice: as a node that forwards, and as one that does not.

</div>

## With your device

You need an **adapter**: a program that joins the examiner to your device. They talk in lines of text through its standard input and output, so any language will do.

| From the examiner | The adapter |
|---|---|
| `air <hex>` | Makes the device receive this chunk, once it is listening. It may be badly formed: that is the idea |
| `send <address> <hex>` | Tells the device to send this content to that address, with acknowledgement |
| `restart` | Cuts the power of the device and gives it back |

| To the examiner | When |
|---|---|
| `can got send restart` | At the beginning: which of the three optional ones it has |
| `air <hex>` | The device has just transmitted this chunk. **All** of them, as they are |
| `got <address> <hex>` | The device has delivered this message to its user. The address is that of the origin |

Only `air` is needed. Without the others, the rules that need them are left as *not tested*.

The device must have:

* The network, `a1150001`, and the key of the test vectors, `00112233445566778899aabbccddeeff`. **Only for this**: everybody knows that key.
* A region without duty cycle, such as `IN865`. With the 1 % of `EU868` it would soon have to keep silent.
* Nobody else in the network.

```bash
python3 documentation/conformance/conformance.py --report result.json -- ./my_adapter
```

It takes some minutes. The exit code is 0 if no obligatory rule fails. A slow adapter needs patience: `--speed 0.5` waits twice as long. `--only tag` repeats only the rules with that word in their title.

Two adapters to copy from: [the one of the library](https://github.com/aris-radio/lib-protoarisr-c/blob/master/test/conformance_device.c), in C, and
[the one of an emulated Heltec V3](https://github.com/aris-radio/firmware-core/blob/main/emulation/conformance_esp32s3.py), in Python, which examines the firmware already compiled.

## How to read the result

| | |
|---|---|
| `ok` | It does what the specification says, in what has been tried |
| `FAIL` | It breaks a *must*. Below is what it did |
| `warn` | It does not follow a *should*. It can talk with the others, but look at why |
| `not tested` | The adapter cannot do it, or it does not apply to that role |

The examination uses random contents. It prints its `seed`: with `--seed` and that number, the contents are the same again.

If you think that the examiner is wrong, it may be. [Tell us](https://github.com/aris-radio/documentation/issues), with the section and the report. When the program and the specification do not agree, the specification rules.

## What it looks at

| Section | Rules |
|---|---|
| 2 | Each chunk transmitted is well formed. It refuses those with any byte changed, cut, with false lengths, with a forged signature or tag, and noise |
| 4 | Window of counters, no counter with two contents, also after a power cut |
| 4.1 | It asks about old counters, and does not believe the answer to another question |
| 5 | HELLO, and the routes that a neighbour announces |
| 6 | It forwards what it must, once, without touching the rest. What it does when the next hop is silent |
| 7 | Acknowledgements, repetitions, fragments and several destinations |

It does not look at the radio, the [change of key](protocol.md#42-change-of-key), the costs and expiry of routes, the repeaters nor the couriers. An examination without failures is not a
certificate: for the seal, see [Compliance](compliance.md).
