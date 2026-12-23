# Python

The package is called `arisr`. It is installed [as in level 1](../start/install.md) and only depends on `pyserial`.

## The shortest useful program

```python
{{#include ../../listings/hello.py}}
```

```bash
python3 hello.py /dev/ttyUSB0 46:c7:cc:09:33:2e
```

<div class="see">

```text
I am b2:ab:fe:75:4f:e8 and I am running
delivered
```

</div>

`with` closes the port at the end, whatever happens. `m.wait(handle)` waits for the result of that message, and keeps for later whatever arrives in the
meantime.

## Opening a module

`Module(port, baud=115200, timeout=2.0)`

`port` can be:

* the name of a serial port,
* a [pyserial URL](https://pyserial.readthedocs.io/en/latest/url_handlers.html), such as `socket://192.168.1.20:4000` for a port shared over the network,
* any object with `read(n)` and `write(bytes)`. This is how you test your program [without a module](#testing-without-a-module).

`timeout` is how long to wait for the module to answer an order, in seconds.

> [!NOTE]
> On opening, DTR and RTS are left released, because on many boards they drive RESET and BOOT0. If you use another program to look at the port, it may restart the module.

## Sending

```python
m.send(data, to="ff:ff:ff:ff:ff:ff", net=0, reliable=False, urgent=False)
```

* `data` is `str` or `bytes`.
* `to` is an address or a list of up to nine.
* `net` is 0 for the network `net_a` and 1 for `net_b`.

It returns a **handle**, a number. For a reliable or urgent message, the result comes later with that number. A broadcast has no result.

| You want | Write |
|---|---|
| To tell everybody | `m.send("lights off")` |
| To be sure | `m.wait(m.send("lights off", to=address, reliable=True))` |
| One of several is enough | `m.send("alarm", to=[a, b, c], reliable=True)` |
| Every one of several | `m.send("alarm", to=[a, b, c], urgent=True)` |
| Another network | `m.send_courier("level 3.2", to=address, dst_net="LAKE")` |

> [!WARNING]
> With several destinations and `reliable=True`, the message is over when the **first of the list** confirms. The others receive it if they can hear it, and nobody checks. Put
> the most important one first, or use `urgent=True`.

`m.wait(handle, timeout=60)` returns `True` or `False`, and raises `ArisrError` if there is still no result after `timeout` seconds. Over several jumps, or when the duty cycle is used
up, a module may go on trying for more than two minutes. Pass a longer time if you need the final word.

## Receiving

```python
for msg in m.messages(timeout=None):
    ...
```

With `timeout=None` it never ends. With a number, it ends after those seconds. Each `Message` has:

| Field | Content |
|---|---|
| `data` | The content, `bytes` |
| `origin`, `dest` | Addresses. `dest` is `ff:ff:ff:ff:ff:ff` for a broadcast |
| `authenticated` | `True` if it was made with the key of the network. **Check it** before obeying |
| `hops` | Jumps made |
| `net` | 0 or 1: by which of your networks it arrived |
| `origin_net` | Identifier of the network where it was written, `bytes`. Different from yours if a courier brought it |

## Everything in one loop

`messages()` discards results. If you send and receive at the same time, use `events()`, which gives you everything in the order in which it happens:

```python
{{#include ../../listings/events.py}}
```

<div class="see">

```text
reading 2 delivered
reading 1 delivered
```

The order is not guaranteed. In this run, the second one arrived first. If yours matters, number the messages, or wait for each one.

</div>

The kinds of events are `Message`, `Result(handle, ok)`, `Chunk` if you have asked for `m.monitor()`, `KeyResult` during a [change of key](keys.md), and the pair
`("ready", state)` when the module has just restarted.

## Asking

```python
m.info()     # Info(board, state, protocol, role, mac, region, sf, freq_hz, bw_hz, radios, max_msg, version)
m.peers()    # a list of Peer
m.stats()    # a dictionary of counters since the last start
```

A `Peer` has `mac`, `next`, `reachable`, `neighbour`, `authenticated`, `metric`, `rssi`, `snr`, `srtt_ms` (usual time until the acknowledgement), `role`, `lat`, `lon` and `net`. Signal, position and
role come from the HELLO of the node itself, so they are only filled in for direct neighbours. The rest read 0, and `node` as role.

The counters:

| Counter | Counts |
|---|---|
| `tx`, `rx` | Chunks transmitted, and chunks of your network received |
| `forwarded` | Passed on for others |
| `delivered` | Messages given to you |
| `retries`, `failed` | Attempts repeated, and messages given up |
| `dropped` | Discarded, for any reason. A growing number with `rx` still is usually a different key |
| `foreign` | Chunks of other networks |
| `auth_fail` | The seal did not fit: altered on purpose, almost always |
| `replay` | Old copies refused |
| `airtime_ms` | Time spent transmitting |

## Configuring

```python
m.configure(net_a=("ARIS", key), region="EU868", sf=9, power=14)
```

`key` is `bytes` of length 16. The module saves, restarts, and takes a moment to answer again. The [Configuration](configuration.md) page has every setting, with the same names.

## When something fails

Everything that the module or the port refuses raises `ArisrError`, with a text that says why:

| Text | What it means |
|---|---|
| `the module does not answer` | Port, baud rate, wiring, or another program using it |
| `… not possible in this role or state` | No network, no radio, or a role that does not send |
| `… no resources` | Too many messages on their way at the same time. Wait for a result and try again |
| `… message too long` | Over `info().max_msg` |
| `… invalid argument` | A value out of range |

A program that runs for months must survive all of them. The [greenhouse recipe](recipes.md#temperatures-to-a-file) shows a way.

## Testing without a module

Give `Module` an object that pretends to be one. `arisr.frame` builds what a module would say:

```python
import arisr

class Pretend:
    def __init__(self, *frames): self.out = b"".join(frames)
    def write(self, data): pass
    def read(self, n):
        r, self.out = self.out[:n], self.out[n:]
        return r

origin, dest = bytes.fromhex("46c7cc09332e"), b"\xff" * 6
message = arisr.frame(0xC0, bytes([0, 1, 1]) + b"ARIS" + origin + dest + b"hello")
print(next(arisr.Module(Pretend(message)).messages(1)))
```

<div class="see">

```text
Message(net=0, authenticated=True, hops=1, origin_net=b'ARIS', origin='46:c7:cc:09:33:2e', dest='ff:ff:ff:ff:ff:ff', data=b'hello')
```

</div>

For something closer to reality, the [emulator](../inside/simulator.md#two-real-binaries-in-the-emulator) gives you two modules with the real firmware on two network ports.
