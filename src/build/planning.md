# Planning a network

A network is planned on a map, with a pencil, before buying the last node. This page gives you the order in which to decide.

## 1. How far does one jump reach?

Nobody can tell you from a table. It depends on the height of the antennas, on what is in between and on the noise of the place. And for ARIS nobody has measured it yet: the "range" of the
live page comes from a formula.

What is known, and always true:

* **Height wins.** Radio waves need an ellipse of free space around the straight line between the antennas, not only the line. At 868 MHz and with 1 km between nodes, that ellipse is some 9 metres in
  radius at the middle point. An antenna at knee height wastes most of it on the ground.
* **Hills are walls.** SF12 does not go through a mountain. A relay on top does.
* **Leaves and water take their part.** A forest in summer is another place than in winter. Leave a margin.

So: take two nodes, go there, and [measure](measuring.md). Two hours of walking are worth more than any calculation.

## 2. Choosing SF

Start with **SF7**. Raise it only if you cannot add a node in between.

| | SF7 | SF9 | SF12 |
|---|---|---|---|
| Margin gained | 0 | 5 dB | 12.5 dB |
| Time for 16 bytes, 125 kHz | 0.14 s | 0.45 s | 3.29 s |
| A jump costs | 1 | 3 times more | 24 times more |

Compare: covering a distance in two jumps at SF7 costs 0.28 s of air. Doing it in one jump at SF9 costs 0.45 s, and at SF12 3.29 s. **Two short jumps are almost always better than a long one.** That is what the network is for.

Over SF10, lengthen also the discovery, with `--hello-s 600`. At SF12, a HELLO takes more than two seconds, and in a band with 1 % the firmware would space them out anyway.

## 3. Where the nodes go

* Draw a line between each pair that must talk. Mark as good only the links that you have measured with an SNR **6 dB over the limit** of the SF: over −1.5 dB at SF7.
* Every node should have **two** neighbours that it can use. With one, the day that it fails, there are two problems.
* A point through which everything passes is a relay. Give it mains power, height and a good antenna. And remember that [its time on the air runs out first](regions.md#what-1--means).
* In a dense place, not everybody needs to forward. Nodes with a bad position or in a corner can have `--relay 0`: fewer copies when something is shouted to everybody.

## 4. How much traffic it can take

All the nodes share a channel. In the simulator, with everything as in reality except the walls:

| Network | Result |
|---|---|
| 60 nodes, `EU868`, SF7, a message every 30 s in the whole network, several jumps | From 98 to 99 % arrive |
| The same, sending without pause | A third is lost: more than the band allows |
| 100 nodes, `US915`, SF7, little traffic | 56 of 56 within 8 seconds |

Count the messages of **the whole network** and not of each node. 60 nodes with one message every 30 minutes each are precisely one every 30 seconds.

If the sum does not fit, in this order: send less often, send several readings together, send only when something changes, lower the SF by adding nodes, or split it in two networks.

## 5. How many nodes

A module remembers 24 nodes with an STM32F103 and 64 with an STM32F411. In a bigger network, those that do not fit are still reached, but by asking everybody to forward: slower, and with more noise. For networks
of more than 24 nodes, use STM32F411 at least in the relays.

## 6. When to split

Two networks with different frequencies do not disturb each other at all. It makes sense when there are two crowded areas with little to say to each other, or two groups that should not read each other. A
[courier](roles.md#courier) joins them. With two radios it can do so without moving.

## A checklist

- [ ] Each link measured, with the antenna in its definitive place
- [ ] Two ways to reach every important node
- [ ] The sum of messages, below what the band allows
- [ ] Same network, key, region, SF and discovery period in all
- [ ] Administration key in each module, and the list in a safe place
- [ ] A test with the most important relay switched off
- [ ] Your country's rules read
