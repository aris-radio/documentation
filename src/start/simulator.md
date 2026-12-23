# Following without hardware

You do not need to buy anything to understand ARIS. The [live network](https://aris-radio.github.io/arisr-live/) is a web page with a
network inside. Each node runs the same program as the real boards. Only the radio waves are pretended.

From here on, each exercise says how to do it **with two boards** and **in the browser**. Do either.

## A tour in five minutes

Open it: <https://aris-radio.github.io/arisr-live/>

1. **The map.** Circles are nodes. Squares are relays, nodes that only pass on the messages of others. A thin line joins two nodes that can
   hear each other.
2. **The buttons above** choose a scene: *Mesh*, *Relay and repeater*, *Courier*, *Attacker* and *60 nodes*.
3. **The form at the side** sends a message. Choose *From*, choose *To*, write something and press *Send*.
4. **The list below** tells what happens, the newest line first.
5. **Speed** is under the map. The mesh starts at one fifth of real time, because the real thing is too quick to follow with your eyes.

<div class="see">

In the scene *Mesh*, a message goes from A to G as soon as the page opens. The list ends up with lines like these (read from
the bottom up):

```text
G receives "Turbine to mast" from A
H forwards the message for G
D forwards the message for G through H
C forwards the message for G through D
A transmits the message for G through C
```

And next to the button, *Delivered in* and a number: a bit more than half a second.

</div>

<div class="try">

Change *Spreading factor*, inside *Radio settings*, from SF7 to SF12. The range written on the map grows from about 5 to about 13 km, and
the time for 60 bytes from 112 milliseconds to more than two and a half seconds. That is the trade of LoRa: farther means slower.

</div>

> [!NOTE]
> Those kilometres come from a formula, not from a measurement. A real place has houses, hills and trees, and the answer is whatever
> you [measure](../build/measuring.md).

## Playing the attacker

Choose *Attacker*. Someone in red has recorded a message that says "Open the gate".

1. Press **Replay last chunk**: it is sent again exactly as it was. The receiver answers, in the list, that it had already received it.
2. Press **Change one bit**: now it is sent with a tiny change. The seal does not fit, and it is rejected.

That is the number and the seal of [the envelope](message.md), at work.

Next: [antenna first](antenna.md). If you are staying in the browser, jump to [your first message](first-message.md).
