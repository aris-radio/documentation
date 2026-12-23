# Finding neighbours

You never told one node about the other. They found each other.

Each node says something like "I am here, and I can reach these others" when it starts, and then about once a minute. This short
announcement is called a **HELLO**. Whoever hears it writes down who spoke and how well it was heard.

## With two boards

```bash
arisr --port /dev/ttyUSB0 peers
```

<div class="see">

```text
mac               net role     route     cost  rssi   snr  next hop
46:c7:cc:09:33:2e   0 node     direct       1   -60     9  46:c7:cc:09:33:2e
```

One line for each node that yours knows. If the list is empty, wait two minutes after configuring both and try again.

</div>

What the columns say:

| Column | Meaning |
|---|---|
| `mac` | Address of the other node |
| `role` | What it does. For now, all are `node` |
| `route` | `direct`: I hear it. `relayed`: I reach it through another. `-`: I know it, and cannot reach it now |
| `cost` | Cost of the way. 1 is one good jump. A weak link costs more than one, so this is not always the number of jumps |
| `rssi` | Strength of the signal. It is negative, and closer to zero is stronger |
| `snr` | How far the signal stands out over the noise. Higher is better |
| `next hop` | Whom I hand the message to |

### Reading the signal

`rssi` is the volume of a voice, and `snr` is how well you tell it apart from the noise of the room. What decides whether a
message gets through is the second.

LoRa has a rare talent: it understands signals **below** the noise. At SF7 it still works at an `snr` around −7, and at SF12 around −20. So do
not worry about a negative number:

| `snr` at SF7 | Link |
|---|---|
| Over 3 | Solid |
| From 0 to 3 | Fine |
| From −7 to 0 | At the edge. Some messages have to be repeated |

<div class="try">

Leave one node still. Move the other to the next room, then to another floor. After two or three minutes in each place, look at `peers`. Which costs
more signal: the distance or the walls?

</div>

## In the browser

1. In *Mesh*, tick **Show discovery in the log**, under the map.
2. Set the speed to *10 times faster*. Lines such as `B announces itself and its routes` appear.
3. Click a node on the map. The panel at the side says its route towards the node chosen in *To*.
4. Drag that node far from the others and wait. The thin lines disappear, and after a while the panel says that there is no route. Bring it back.

It did not notice at once. Nobody announces "I am leaving". The others realise when they stop hearing it.

## When a node leaves

If a node goes silent, the others keep it in the list for some three and a half announcements, some minutes. If somebody tries to use it in the
meantime and gets no answer, they realise much sooner.

Next: [a message that jumps](third-node.md).
