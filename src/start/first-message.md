# Your first message

Two nodes, one key, one message.

## With two boards

Antennas on. Nodes two or three metres apart. Both connected to the computer, or each to its own.

### 1. Create the key

```bash
arisr keygen
```

<div class="see">

A line of 32 characters, digits and letters from `a` to `f`. Yours is different from any other in the world:

```text
3f0c9a7be1d24586a0f7c3912be85d64
```

</div>

This is the key of your network. Whoever has it can read everything and send orders. Keep it in your password manager, do not send
it by email, and do not use the one of this page.

### 2. Give both nodes the same network

```bash
arisr --port /dev/ttyUSB0 config --net-a ARIS --region EU868 --sf 7 --power 2
```

It asks for the key. Paste it and press Enter. **You will not see anything while you paste**: it is on purpose, so that nobody
reads it over your shoulder.

What each part says:

| Part | Meaning |
|---|---|
| `--net-a ARIS` | Name of the network: exactly four characters. Choose your own |
| `--region EU868` | The rules of your place. See [the table](boards.md#868-or-915-the-number-that-must-match) |
| `--sf 7` | Fastest speed, shortest range |
| `--power 2` | Lowest power, because the nodes are close |

<div class="see">

```text
saved, the module restarts
```

The light goes from two flashes a second to **one every two seconds**. If it goes to five a second, the node does not find its radio: check
[the wiring](first-boards.md#wiring).

</div>

Repeat it with the other node, with the same name, the same region, the same speed and **the same key**:

```bash
arisr --port /dev/ttyUSB1 config --net-a ARIS --region EU868 --sf 7 --power 2
```

### 3. Listen in one, speak in the other

Open two terminals. In the first one, listen:

```bash
arisr --port /dev/ttyUSB1 listen
```

It shows nothing, and does not return. It is waiting. In the second one, speak:

```bash
arisr --port /dev/ttyUSB0 send "hello"
```

<div class="see">

In the terminal that listens:

```text
b2:ab:fe:75:4f:e8 -> ff:ff:ff:ff:ff:ff  hops=1  b'hello'
```

Who sent it, for whom, how many jumps, and the text. The address made only of `ff` means *everybody*. The one that sends prints nothing: it
shouted, and nobody has to answer.

</div>

That is it. Those five letters went through the air.

### 4. Ask for an answer

Now send to one node only. You need its address, the `mac` line of `arisr info`:

```bash
arisr --port /dev/ttyUSB0 send "door open" --to 46:c7:cc:09:33:2e
```

<div class="see">

```text
delivered
```

The other node answered "I have it". If you switch it off and repeat, it takes most of a minute, because the node tries six times, and then it says
`not delivered`.

</div>

Press Ctrl + C in the other terminal to stop listening.

> [!NOTE]
> Only one program at a time can use a port. While `listen` is running, any other order to **that** node fails or gets no answer. Stop it first.

## In the browser

1. Open the [live network](https://aris-radio.github.io/arisr-live/) and stay in *Mesh*.
2. In *From*, choose A. In *To*, choose *Everyone*. Write `hello` and press *Send*.
3. Look at the list: `receives "hello" from A`, once for each node that got it.
4. Now choose G in *To* and press *Send* again. A message comes out, and a while later the acknowledgement comes back. In the map, data is orange and
   acknowledgements are green.

<div class="try">

What if the key is wrong? With boards, repeat step 2 in one of them with a new key from `arisr keygen`, and send again. Nothing arrives, and
there is no error either: to that node, your message is noise from strangers. Put the good key back.

</div>

Next: [finding neighbours](neighbours.md).
