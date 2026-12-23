# Your first project: a mailbox

A mailbox far from home that tells you when somebody opens it. No programming in the mailbox, and seven lines in the computer, already written.

## The trick

The firmware watches a button: the pin called **PA0**. When it is joined to GND, the node sends a message to the whole network that says
`ARISR button`. It is meant for testing, and it is all that we need.

Instead of a button, we use a **reed switch**: a small glass tube with a contact that closes when a magnet comes near. They are sold for doors
and windows, in pairs, for very little.

* The switch goes on the inside of the mailbox, with one wire to PA0 and the other to GND. It does not matter which.
* The magnet goes on the door, so that with the door closed it is next to the switch.

Open door: the magnet moves away, and the contact opens. Closed door: the contact closes, and the node speaks. One message for each visit.

## You need

* The [two nodes](first-message.md), already talking to each other.
* A reed switch with its magnet, of the kind called *normally open*. It is the most common.
* A plastic box, and power for the mailbox node: a USB charger, or a power bank.

> [!NOTE]
> The radio of the node listens all the time, also when nothing happens, and there is no way to put it to sleep yet. With a power bank, expect to
> recharge it often. Nobody has measured how often. Some power banks also switch themselves off when little is drawn from them.

## 1. Try it on the table

In the node of the house:

```bash
arisr --port /dev/ttyUSB0 listen
```

Bring the magnet near the switch of the other node.

<div class="see">

```text
46:c7:cc:09:33:2e -> ff:ff:ff:ff:ff:ff  hops=1  b'ARISR button'
```

Take the magnet away and bring it back: another line. If you leave it there, there is only one.

</div>

## 2. Something nicer than a line

Save this as `mailbox.py`:

```python
{{#include ../../listings/mailbox.py}}
```

And run it, with the port of the node of the house:

```bash
python3 mailbox.py /dev/ttyUSB0
```

<div class="see">

```text
waiting for the mailbox
11:34 somebody opened the mailbox 46:c7:cc:09:33:2e
```

</div>

You do not have to understand each line. Two are worth a look:

* `for msg in m.messages()` means "for each message that arrives, do the following".
* `msg.authenticated` means "the seal was good". Without that check, on a network without a key anybody could announce visits.

## 3. To the street

1. Before closing the box, set the power for the distance. A new node uses 14 dBm, or the limit of its region if that is lower, but we lowered it to 2 for the table:

   ```bash
   arisr --port /dev/ttyUSB1 config --power 14
   ```

   Do it in both. The firmware never goes over the limit of your region.
2. Antenna upright. If the mailbox is made of metal, the antenna goes **outside**.
3. Put it in place and look at `arisr peers` in the house. A negative `snr` close to −7 is the edge.
4. If it does not reach, you have two options. Put a third node halfway, with only power, and it will [pass the message on](third-node.md). Or change
   **all** the nodes to `--sf 9`, which is slower and reaches farther.

## What could go wrong

The mailbox shouts to everybody, and nobody confirms. If a car passes just then, or two nodes speak at once, a visit may be lost. For a mailbox it
does not matter. For a gate or an alarm it does, and then you want messages with acknowledgement: [Recipes](../build/recipes.md) has them.

<div class="try">

Without boards? In the browser, choose the *Relay and repeater* scene. A is the mailbox, D is your house, beyond the hill. Send "opened" from A to D. Now
switch off B, or drag it away. How would you place the nodes so that no single one of them can leave you without news?

</div>

You have finished the exercises of level 1. If something resisted, the next page is for you. If you want more, go on to
[level 2](../build/overview.md).
