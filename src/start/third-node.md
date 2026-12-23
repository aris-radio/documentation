# A message that jumps

Here is the reason for a network, instead of two walkie-talkies.

![A cannot reach C. B, in the middle, receives the message and passes it on](../images/hop.svg)

A and C are too far apart. B hears both. When A wants to talk to C, it hands the message to B, and B passes it on. The "received" of C
comes back by the same way.

B did not need any configuration for this. From the HELLO of each one, A learnt that B knows how to reach C.

## With three boards

Prepare the third node as in [the first message](first-message.md), with the same network and the same key.

1. Put B in the middle: at home, in the corridor or on the stairs.
2. Take A and C away from B, in opposite directions, until they stop hearing each other. With `--power 2` a few thick walls may be enough. If you have a lot of
   space, two different floors.
3. Wait some minutes and ask A:

   ```bash
   arisr --port /dev/ttyUSB0 peers
   ```

<div class="see">

C appears as `relayed`, and its `next hop` is the address of B. In `cost` there is a 2 or more. Something like this, with your addresses:

```text
mac               net role     route     cost  rssi   snr  next hop
46:c7:cc:09:33:2e   0 node     direct       1   -60     9  46:c7:cc:09:33:2e
7a:10:3c:55:e2:91   0 node     relayed      2     0     0  46:c7:cc:09:33:2e
```

The signal of a node that you do not hear directly is not known, hence the zeros.

</div>

4. Leave `arisr listen` running in C and send from A with `--to` and the address of C.

<div class="see">

In A, `delivered`. In C, the same line as always, with one difference: `hops=2`.

</div>

If C appears as `direct`, they still hear each other. Move farther away.

<div class="try">

Switch B off and send again. A still trusts the old route and tries several times, with ever longer pauses. In the end you read `not delivered`, or
`no result within 60 s` if the node is still trying when the tool gets tired of waiting. Switch B on, wait for a couple of minutes, and send once more.

</div>

## In the browser

1. Choose *Mesh*, and send from A to G. The dotted line on the map is the route, for example A, C, D, H, G: four jumps.
2. Click the second node of the route and press **Switch off**. Set the speed to *Real time*.
3. Send again.

The first attempts go to a node that is no longer there. The list says `A got no acknowledgement and will try again`. After some fifteen seconds
A stops trusting that route, shouts to everybody, and the message arrives by another way. Nobody told A what to do.

## How far can it go?

Each message may make up to 7 jumps. It is a brake, so that no message goes round for ever.

More jumps are not free: each one takes the same time on the air again, and everybody shares the same channel. Two or three jumps are comfortable. If you need many,
read [Planning a network](../build/planning.md).

Next: [what the lights mean](lights.md).
