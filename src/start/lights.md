# What the lights mean

A node has no screen. It has lights, and they are enough to know how it is from across the room.

![Flashes of the status light: one every two seconds, two a second, five a second](../images/lights.svg)

| Status light | Means | What to do |
|---|---|---|
| One flash every 2 seconds | Working | Nothing |
| Two flashes a second | It has no network yet | [Give it one](first-message.md) |
| Five flashes a second | It has a network, and does not find its radio | Check the wiring, or the module |
| Off or fixed | It has no power, or no firmware | Check the cable, then [load the firmware](first-boards.md#loading-the-firmware) |

There are two more lights. They light up for an instant each time:

* **TX**: this node has just transmitted. It may be its own message, or that of another node that it passes on.
* **RX**: it has just received something on its channel. It may also be from a network that is not yours.

On a Blue Pill, the status light is the one on the board. TX and RX only exist if you [added them](first-boards.md#wiring).

> [!NOTE]
> "No radio" is only known once there is a network. A new node with the radio badly wired also flashes twice a second, because it has not tried
> to use it.

<div class="try">

With two nodes working and nobody sending anything, watch TX and RX for five minutes. Those lonely flashes, about once a minute, are the
[HELLO](neighbours.md) of each one. When TX of one flashes, RX of the other does too.

</div>

Next: [your first project](mailbox.md).
