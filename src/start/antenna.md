# Antenna first

One rule, before anything gets power:

> [!CAUTION]
> **Connect the antenna first. Then the power.** To take the antenna off, remove the power first. A radio that transmits without an antenna
> can break, and it will not look broken.

A node with a network configured transmits by itself, a few seconds after getting power, to look for others. You do not have to send
anything for it to happen.

## Which antenna

* **The one of your band.** An antenna is cut to a length. One for 433 MHz works badly at 868 or 915 MHz, even if the connector fits.
* **The one of your connector.** Small modules use a tiny round connector called U.FL, which is pressed on. It lasts only a few dozen
  uses, so connect it and leave it. Bigger ones use SMA, which is screwed on by hand.
* **Beware of RP-SMA.** It looks like SMA, and screws in, but the centre pin does not touch. It is common in WiFi antennas.

## How to place it

* **High.** A metre up is worth more than any other improvement.
* **Upright, and the same way in all the nodes.**
* **Away from metal**, from the ground and from your body. Not inside a metal box.
* **Outside, or next to a window**, rather than behind thick walls.

## Not too close

On the table, put the nodes two or three metres apart and use the lowest power. Two radios touching each other are like two
people shouting ear to ear: nobody understands anything, and it looks like a fault. We do this in [the first message](first-message.md).

## Is it legal?

You may use these bands without a licence, within limits of power and time that depend on the country. The firmware brings
reasonable values for [seven regions](../build/regions.md). They are a starting point and not legal advice: whoever turns the radio on is
responsible.

Next: [building your first two nodes](first-boards.md).
