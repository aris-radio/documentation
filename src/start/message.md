# What a radio message is

A radio message is a letter shouted across a field. Everybody in range hears it. That one fact explains most of what follows.

If everybody hears it, the letter must say **who it is for**. If anybody can listen, what it says must be **locked**. And if somebody
can shout pretending to be you, it needs a **seal** that only your group can make.

![A message drawn as an envelope: network, from, to and number outside; the content locked inside; and a seal](../images/message.svg)

## The four things outside the envelope

* **Network.** A name of four letters, such as `ARIS` or `FARM`. A device ignores the messages of other networks.
* **From and to.** Every device has an address, such as `b2:ab:fe:75:4f:e8`. It is made of six numbers from 0 to 255, written with two
  characters each. You never have to invent one: each device makes its own the first time that it starts, and keeps it.
* **Number.** Each message has a higher number than the one before. If somebody records a message and sends it again tomorrow, its
  number is old, and nobody pays attention.

## The inside and the seal

The content is locked with the **key** of the network: a secret number that you create once and put in all your devices. Without the
key, the content looks like noise.

The seal is calculated from the key and from the whole message. If one single letter changes on the way, by accident or on purpose, the
seal no longer fits and the message is thrown away.

> [!NOTE]
> The outside is not locked. A curious neighbour cannot read what your devices say, but can see that they are talking, when, and how
> long the messages are.

## Did it arrive?

When you shout across a field, you wait for a "yes!". Here it is the same. The device that receives answers with a short message
called an **acknowledgement**. If it does not come, the sender tries again, up to six times, waiting longer each time.

You choose, for each message, whether you want that answer:

| | With acknowledgement | Without |
|---|---|---|
| For whom | One device, or a short list | Everybody in the network |
| You know if it arrived | Yes | No |
| Good for | "Open the gate" | "It is 21 degrees", every ten minutes |

## Why it is slow, and why that is good

The radio in these devices uses a way of talking called **LoRa**. It speaks slowly and clearly, so that a weak and distant signal
is still understood. A short message takes about a tenth of a second at the fastest setting, and up to three seconds at the slowest.

That is why ARIS carries short texts and numbers, and not photos.

There is another reason to be brief. In many countries the law shares these radio bands by time. In Europe, on the channel
that ARIS uses, each device may speak 1 % of the time: 36 seconds in every hour. The firmware counts for you and
waits when it has to.

<div class="try">

Open the [live network](https://aris-radio.github.io/arisr-live/) in another tab. Coloured circles grow from the nodes: each one is a
message being shouted. Click a line of the list under the map, then scroll down to *What travels through the air*. There is the
envelope, piece by piece. Untick *Open with the network key* and watch the inside become noise.

</div>

Next: [the parts of a kit](kit.md).
