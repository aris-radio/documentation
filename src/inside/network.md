# The network algorithm

The [specification](protocol.md) says what must be done. This page says how `arisr_node.c` does it, with its numbers, and why. The numbers marked as *local* may be different in another implementation without losing compatibility.

There are five pieces: discovery, routes, forwarding, delivery from end to end, and freshness.

## Discovery

Each node except repeaters transmits a HELLO: who I am, what role I have, where I am, and which nodes I can reach with which metric. It is transmitted with TTL 1, and nobody repeats it.

* **When.** Within the first second after starting, asking for an answer. Then each period, 60 s, with ±10 % at random so that two nodes that have coincided do not do it for ever.
* **After a change**, one is brought forward, with a random wait. At most ten in a period.
* **Size.** 21 routes fit. With more, those that have changed go first and the others take turns, and routes live as many times longer as there are turns.
* **Duty cycle.** The space between HELLOs is at least that which makes them take up half of what the region allows. With SF12 in `EU868` it is minutes, and routes live longer accordingly.

## Routes

It is a **distance vector with sequences**, of the DSDV family. Each node knows, for each destination, one thing only: the next hop, and what it costs.

![D announces itself; C, B and A add the cost of each link and learn the way](../images/routes.svg)

### The cost of a link

It comes from the SNR margin over the limit of the SF, smoothed over the HELLOs received (*local*):

| Margin | Cost |
|---|---|
| 10 dB or more | 1 |
| 6 dB | 2 |
| 4 dB | 5 |
| 2 dB | 9 |
| Less | 16 |

It does not grow evenly, and that is on purpose. A link at the edge loses half of its chunks, and each loss is repeated. **Two solid jumps must beat one bad one.** Counting only jumps, as many networks do, chooses precisely the longest and worst links.

A first HELLO is taken with 2 dB less: one lucky reception proves little. After that, each HELLO moves the smoothed value a quarter of the difference, so that the cost does not swing with each fade. If HELLOs have been missed in between, it goes down 3 dB more.

### Why sequences

The classic trouble of a distance vector is the loop. A loses the link with D and asks B; B says "I reach it", because it learnt it from A. And the messages go from one to the other.

The sequence cuts it. Only the destination raises its own number, by two, with each HELLO: always even. News with a higher number wins over whatever was there. When somebody finds a broken link, it announces the destination as unreachable with the
number **plus one**: odd. It beats the old route everywhere, and is beaten by the next HELLO of the destination itself, if it is alive.

With the same number, the lowest metric wins. There is also a *local* brake: a newer route that is worse by more than 2 does not replace one that works, unless it is much newer.

### Links in one direction only

A hears D, and D does not hear A: a better antenna, or noise at one of the two ends. The HELLOs of D say that the way is good, and nothing that goes by it arrives. So a neighbour that did not take over what it was given
costs 16 more (*local*), and 32 more if it happens again. The extra goes down by one with each of its HELLOs, and disappears as soon as something gets through. If there is another way, it is used; if there is not, this one goes on being tried.

### When a route ends

* It expires if nobody refreshes it in 3.5 periods. The application is told, as with any other change of route.
* It breaks when two chunks in a row are not taken over by the next hop. This is much faster than waiting for the expiry.
* The message that found the broken link does not wait for that. Whoever was carrying it, floods it: see [the specification](protocol.md#6-forwarding).
* A node that restarts begins again with a low sequence. Its neighbours take it at once, and it jumps over its old number as soon as somebody announces it.
* If the table is full of live routes, new distant destinations are not stored. They are reached by flooding. Evicting others would only make everybody announce the same things over and over again.

## Forwarding

A chunk with a route carries the address of the next hop in NEXT, and only that one forwards it. Without a route it is **flooded**: everybody repeats it once.

What stops a flood from being a disaster:

* Each node remembers the last 48 chunks (*local*) and does not repeat any.
* Before repeating, it waits a random time, up to three times that of the chunk.
* If in the meantime it hears **two** others repeat it, it does not: its zone is already covered.
* TTL starts at 7 and goes down at each hop.

### Confirmation without extra traffic

![A hands the chunk to B. When B passes it on, A hears it and knows that B has it. If A hears nothing, it repeats](../images/hop-by-hop.svg)

Radio is heard by everybody. When B passes the chunk on to C, A hears it too, and that is the confirmation. It costs nothing. At the last hop there is nobody to pass it on, so the acknowledgement itself serves.

If A hears neither one nor the other, it repeats the same bytes. Three transmissions in total. The wait is the time of the chunk plus that of an acknowledgement, 60 ms, and something at random.

Repeating at the hop, and not from the origin, is what makes long paths possible. If each hop loses 20 %, a path of four without repetition arrives 41 % of the time. With up to three transmissions at each hop, 97 %.

## Delivery from end to end

**Stop and wait.** Each message goes chunk by chunk, and the next one leaves when the last one has been acknowledged. In LoRa, with a single channel and half duplex, having several on the way only makes them collide with each other.

**How long to wait** is measured, as in TCP: the mean of the round trips and its deviation, for each destination.

```text
wait = mean + 4 × deviation
```

It has a minimum, so that one repetition inside the path fits. If there is no measurement yet, it is estimated from the time on air and the metric. Each attempt doubles it, up to eight times. The acknowledgement brings back the number of the attempt, so that it is always known which transmission is being
measured.

**Six attempts.** From the fourth on, the route to that destination is declared broken: something is wrong with it although each hop looks well.

**Several destinations.** Each one answers in its own slot, in the order of the list, so that the answers do not collide.

**Two answers alike.** An acknowledgement carries the counter of what it acknowledges. The message number has 7 bits and repeats every 128 messages, so that a recorded acknowledgement could confirm another message. With the counter it cannot.

## Freshness

This is the most delicate part. Read it slowly.

The window that detects old copies is in RAM. When a node restarts, it has forgotten everything. An attacker who recorded yesterday "open the gate" only has to wait for a power cut.

Storing each counter in flash is not an option: it would wear out. The solution has three parts.

### 1. Counters advance together

Before each message, a node moves its counter above the highest one that it has heard from **anybody**. It is a logical clock, as Lamport described it. All the counters of the network are thus more or less at the same height.

### 2. A floor

Each node keeps in flash a limit that is always above everything that it has accepted. It raises it in blocks of 1024, *before* accepting. On starting, that limit is the **floor**: what is below may be old. What is above is surely new.

As the counters advance together, new messages are almost always above the floor. Nothing more is needed, and the message is accepted at once.

### 3. The question

A node that lags behind, because it was off or far away, sends something new with a low counter. For that case only:

![B has restarted and receives a message below its floor. It asks A with a counter never used. A answers with that counter and with the list of what it has on its way. B delivers](../images/freshness.svg)

The key is in the question. Its counter has never been used, and the answer must bring it back inside the encryption. An attacker cannot have recorded an answer to a question that had not been asked.

It costs two short chunks, once for each origin and restart. The hop by hop repetition takes advantage of them too: the question proves that the message arrived.

## The air

Before transmitting, three doors in this order:

1. **The allowance.** A bucket with 10 % of what an hour allows, that fills during the hour with the other 90 %. If the longest chunk needs more, as with SF11 and SF12 at 1 %, the bucket is as large as that chunk and fills more slowly. With it, **no** window of an hour goes over the limit, wherever it starts.
2. **The channel.** The radio listens for a couple of symbols (CAD). If somebody is speaking, it waits a random time.
3. **The turn.** After each transmission, a node keeps silent for a few milliseconds, so that another may enter.

If the radio does not say that it has finished, the network layer goes on by itself half a second later than expected, and the application restarts a radio that has been stuck for 15 seconds, or that for a
minute only says that it is busy. A module that finds no radio looks for it again every 30 seconds.

## The change of key

![Phase 1, each module receives the next key; phase 2, one starts using it and the rest follow; phase 3, the previous key is forgotten](../images/rekey.svg)

A module has room for **one** extra key. Before the change it is the next one, and afterwards the previous one. A chunk that does not open with the current key is tried with the other:

* If it opens with the **next** one, somebody has already changed. This module changes too, and brings its HELLO forward by up to 3 seconds, so that the change goes on spreading.
* If it opens with the **previous** one, the other has not heard about it. It is answered with the key that it understands, during an hour.

Nobody coordinates it, and there is no moment in which the network is split. If a module had been far away during the change, it changes when it comes back and hears the first chunk.
