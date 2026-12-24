# The specification

*ARIS Radio protocol, version 3.*

This page is the reference: with it alone, a compatible implementation can be written. For the reasons behind it, read [the network algorithm](network.md) and
[the security model](security.md). To check an implementation, there are [test vectors](test-vectors.md).

The words *must*, *should* and *may* have the meaning of RFC 2119. Numbers are big endian and bit 31 is the most significant
bit of a word. A *chunk* is one radio packet, at most 255 bytes.

## 1. Radio

Everything from section 2 on is the same with any radio that carries whole packets of 255 bytes. Every node of a network must use the same *radio profile*.
There are two; a maker may add others, with another name.

### 1.1 LoRa profile

LoRa modulation with explicit header, CRC on, preamble of 8 symbols and sync word `0xA5`. Every node of a network must use the same
frequency, bandwidth and spreading factor. Default channels, with SF7 (SF9 in EU869) and coding rate 4/5:

| Region | Frequency (MHz) | Bandwidth (kHz) | EIRP (dBm) | Duty cycle |
|---|---|---|---|---|
| EU868 | 868.3 | 125 | 14 | 1 % |
| EU433 | 433.575 | 125 | 10 | 10 % |
| US915 | 914.2 | 500 | 20 | none |
| AU915 | 921.4 | 500 | 20 | none |
| AS923 | 923.2 | 125 | 13 | 1 %, 400 ms per transmission |
| IN865 | 865.4025 | 125 | 20 | none |
| KR920 | 922.1 | 125 | 10 | none, listen before talk |
| EU869 | 869.525 | 125 | 27 | 10 % |

This table is a starting point and not legal advice: whoever operates the device must check the rules in force.

### 1.2 FSK50 profile

2-GFSK (BT = 0.5) at 50 kbit/s with 25 kHz of deviation, most significant bit first: preamble of 5 bytes `0xAA`, sync word `A5 2D D4 C3`, length (1), chunk, and CRC-16 (2). Length, chunk
and CRC are whitened. The [exact values](radios.md#fsk50-exactly) are in the page of the radios. The frequency, power and duty cycle are those of the region; it must not be used where the rules ask for a wider
signal (US915, AU915).

### 1.3 Channel

A node must listen (channel activity detection) before transmitting and wait a random time if the channel is busy.

## 2. Chunk

![Fields of a chunk with their sizes, and the bits of CTRL and CTRL2](../images/chunk.svg)

| Field | Bytes | Content |
|---|---|---|
| ID | 4 | Network identifier |
| ARIS | 4 | The letters `ARIS`, each plus the signature byte of the network (section 4), modulo 256 |
| CTRL | 4 | Section 2.1 |
| O | 6 | Address of the origin. Never that of a group (lowest bit of the first byte at 1): such a chunk must be rejected |
| D | 6 | Address of the destination, `FF:FF:FF:FF:FF:FF` for everyone |
| X | 6 × DEST | Additional destinations, at most 8 |
| R | 6 | Address of the relay that sends this copy. Only if FROM = 1 |
| CTRL2 | 4 | Section 2.2 |
| CRCH | 2 | CRC of everything before it |
| DATA | 8 × DL | Section 2.3 |
| CRCD | 2 | CRC of DATA |
| ID | 4 | Network identifier again, end mark |

CRC is CRC-16-CCITT, polynomial `0x1021`, initial value `0xFFFF`, neither reflected nor inverted. Addresses must be unicast (even first byte).

### 2.1 CTRL

| Bits | Name | Meaning |
|---|---|---|
| 31–28 | VER | 3 |
| 27–20 | DEST | Number of **additional** destinations: 0 for a single one |
| 19–17 | OPT | 0 data, 1 acknowledgement, 2 hello, 3 courier, 4 freshness (section 4.1), 5 administration (section 4.2), 6 typed message (section 7.1). 7 is reserved |
| 16 | FROM | R is present |
| 15–10 | SEQ | Fragment number, 0 to 63 |
| 9 | RET | The origin repeats until it is acknowledged |
| 8 | MD | More fragments follow |
| 7–1 | ID | Message number, 0 to 127 |
| 0 | MH | CTRL2 is present: must be 1 |

### 2.2 CTRL2

| Bits | Name | Meaning |
|---|---|---|
| 31–24 | DL | Length of DATA in units of 8 bytes |
| 23 | FEAT | Must be 1 |
| 22, 21 | NEG, FREQ | Reserved for the negotiation of version 1. Sent as 0, carried unchanged by relays |
| 20–18 | SEC | 0 no encryption, 1 AES-128-GCM |
| 17–14 | TTL | Hops left. Starts at 7 |
| 13–11 | ATT | Attempt number of the origin, from 0 |
| 10 | URG | Every destination must acknowledge, not only the first |
| 9 | NHP | DATA starts with NEXT |
| 8–6 | PAD | Bytes of zeros at the end of DATA |
| 5–0 | | Reserved: sent as 0, ignored |

### 2.3 DATA

`[NEXT (6) if NHP] | CTR (4) | payload | [TAG (8) if SEC = 1] | zeros (PAD)`

* **NEXT**: the only neighbour that forwards this chunk. Without it, the chunk is flooded.
* **CTR**: chunk counter of the origin (section 4).

With one destination a chunk carries up to 190 bytes of payload, also after a relay adds its address.

### 2.4 Reception

A receiver must check, in this order, ID, ARIS, version, that the length computed from the fields is the length received, CRCH, end
mark, CRCD and TAG, and must drop the chunk without answering if any of them fails. No field may be used to read memory before
the length check.

## 3. Roles

| Role | Sends user messages | Forwards | Has the key |
|---|---|---|---|
| Node | yes | if configured as relay | yes |
| Relay | no | yes, by routes | yes |
| Repeater | no | yes, repeats every valid chunk once | does not use it: checks signature and CRC |
| Courier | yes | yes, and carries messages between its two networks | those of both |

Whatever listens to the channel without belonging to the network sees a foreign ID or signature and must ignore the chunk.

## 4. Security

From the 16 byte network key K, with AES-CMAC (RFC 4493) as in SP 800-108 in counter mode:

```
derive(label) = CMAC(K, 0x01 | label | 0x00 | ID | 0x00 0x80)
encryption key = derive("ARISR3-ENC")
signature byte = first byte of derive("ARISR3-SIG")
```

The payload is encrypted with AES-128-GCM and a tag of 8 bytes.

* Nonce: `O | 0x00 0x00 | CTR`
* Associated data: `ID | CTRL with FROM = 0 | CTRL2 & 0x00FC0400 | O | D | X`

CTR must never repeat for the same O and K, not even after a restart: a node must store a limit in permanent memory **before** using
the counters below it, and start from that limit. Retransmissions of the same fragment keep the counter, because the content is the same.

A receiver keeps for each origin the highest counter accepted and which of the 64 before it were received. It must reject what is older than
the window. A counter already received is not delivered again, but is acknowledged again if it asks for it, once for each attempt, or more if its confirmation was lost (section 6).

### 4.1 Freshness

The windows are in RAM. A node that restarts, or that has to forget another one for lack of memory, could take a recorded chunk for a new one.
This applies to messages: OPT 0, 3, 5 and 6.

* **Counters advance together.** A node starts each message and each HELLO with a counter above the highest one that it has heard in any
  authentic chunk, unless a message of its own is waiting for its acknowledgement. It must ignore counters from `0xF0000000` on.
* **Limit.** Before accepting a message, its counter must be below the limit in permanent memory: if it is not, the limit is raised first.
* **Floor.** After a restart, the floor is the stored limit. On forgetting a node from which it accepted messages, the floor rises above
  the last counter of that node.
* A message from an origin without a window is accepted if its counter is not below the floor. The new window must not reach below the floor.

Below the floor it may be a message from a node that lags behind, so its origin is asked:

1. The destination keeps the chunk without delivering or acknowledging it, and sends to the origin a chunk OPT 4 with RET = 1, no payload, and the low
   7 bits of its CTR as ID. It asks once for each attempt received. To repeat the question it keeps CTR and increases ATT; it must take a new CTR
   after 8 times or when the last one is older than the *recent* time below.
2. The origin answers with OPT 4, RET = 0, the same ID and ATT, and as payload the CTR of the question (4) followed by the CTR (4 each) of its
   messages that may still be on their way: those not acknowledged yet, and the unacknowledged kind sent recently (20 s, or 12 times the time on air of
   66 bytes if longer).
3. The destination must ignore an answer that does not carry the CTR of its last question. With a valid one, it opens the window at the CTR
   of the answer, with everything before it closed except the counters listed, and processes the chunk that it kept.

For hop by hop repetition, the question confirms the reception of the message, and the answer, that of the question.

### 4.2 Change of key

Each module may have an *administration key* that only its owner knows. With it, the key of the network is changed without visiting the modules, and one
that was stolen is left out because it never gets the next key.

* A chunk OPT 5 carries an order or its answer, as an acknowledged message of one chunk. Relays also accept those addressed to them; repeaters do not.
* Payload: SERIAL (6), body, tag (8). The body is encrypted with AES-128-GCM and a key derived from the administration key as in section 4, with the
  label `ARISR3-ADM` and context 0. Nonce: 0 in an order or 1 in an answer, five zeros, SERIAL. Additional data: MAC of the module that receives the order.
* Order: 1, network ID (4), next key (16). Answer, with the same SERIAL: `0x81`, result (1), 0 if the key has been stored.
* A module must ignore an order whose SERIAL is not greater than that of the last one obeyed, which it keeps in permanent memory.

A module that has stored the next key goes on transmitting with the current one and accepts both. The change starts at one node, which
begins to use the next key and sends a HELLO. The others change when they receive the first authentic chunk with it, and send theirs, so
that the change spreads over the network. During one hour they still accept the previous key, and then forget it.

A network without key is *public*: SEC = 0, signature byte 0, no tag. It gives no protection at all.

## 5. Discovery and routes

Every node except repeaters broadcasts a HELLO (OPT 2, TTL 1, never relayed) at start and then periodically, 60 s by default with ±10 % of
random variation.

| Bytes | Content |
|---|---|
| 1 | 0 request: neighbours should answer soon with theirs. 1 beacon |
| 1 | Role: 0 node, 1 relay, 2 repeater, 3 courier |
| 1 | 1 if it forwards |
| 1 | Sequence of the node, increased by 2 with every HELLO, always even |
| 4 + 4 | Latitude and longitude, signed, 10⁻⁷ degrees. 0, 0 = unknown |
| 1 | Number of routes, at most 21 |
| 8 each | Destination (6), metric (1), sequence (1) |

Routing is a distance vector with destination sequences (DSDV):

* The cost of a link depends on the smoothed margin of SNR over the demodulation limit: 1 from 10 dB, 2 from 6, 5 from 4, 9 from 2,
  16 below. These values are not normative; two solid links should cost less than one at the edge. A neighbour that is heard, but that did not
  take over what it was given, should cost more until something gets through it: the link may work in one direction only.
* Metric 64 or more is *unreachable*. The metric through a neighbour is what it announces plus the cost of the link.
* A newer sequence replaces an older one. With the same sequence, the lower metric wins. A newer but clearly worse route should not replace one that works.
* A node that detects a broken link announces the routes through it as unreachable with an odd sequence.
* A route not refreshed in 3.5 periods expires. Only a **newer** sequence refreshes it: the same one heard again, from anybody, proves nothing about the destination.
  An expired or unreachable route is taken again only with a newer sequence, during three periods more.
* The HELLO of a node is always proof that it is there, also with an older sequence: it has restarted. The neighbour takes the route, and goes on announcing the highest sequence that it knew.
* A node that hears its own address announced with a newer sequence than its own goes on from the next even number after that one.

Triggered HELLOs may be sent after a change, at most ten in a period. In regions with a duty cycle limit, HELLOs should use at
most half of it: a node spaces them out, and lengthens the life of the routes accordingly.

## 6. Forwarding

A node that forwards and receives a chunk not addressed only to itself, for the first time, with TTL > 1 and, if NHP = 1, with NEXT equal to its address, must send a copy with:
FROM = 1, R its address, TTL one less, NEXT the next hop (or NHP = 0 if it has no route) and both CRC updated. Nothing else may change: the
tag protects it.

*For the first time* is decided with origin, CTR, ATT and OPT. In a flood, copies wait a random time and may be cancelled if two others have
already been heard.

**Hop by hop repetition.** Whoever sends a chunk with NEXT should listen for that neighbour passing it on (same chunk, R = NEXT) or for the
acknowledgement of the destination. If it hears neither, it sends the same bytes again, up to three times in total. After two
chunks in a row without confirmation the link is considered broken.

**When the next hop does not answer.** After the third time without confirmation, if NEXT is not the destination:

* A node that was forwarding the chunk, or that sent an acknowledgement or an answer of its own, must send it once more **with NHP = 0**: a flood, with the same TTL as before. The others have not forwarded that chunk, so they do now.
* The origin of a message need not repeat it at once: its next attempt goes with NHP = 0.

If NEXT is the destination, there is no other way to look for: the origin finds out by the missing acknowledgement. A relay does not acknowledge messages of users, so that its silence is not a broken link.

**When the confirmation was lost.** A node that receives, with NEXT equal to its address, a chunk that it has already forwarded, and is no longer waiting for the confirmation of its own next hop, should send it
again **with TTL = 1 and NHP = 0**. Whoever repeated it hears its confirmation, and nobody else forwards it. The destination does the same with its acknowledgement, which it sends again if it is not still sending the first one.

## 7. Messages

**Fragments.** A message longer than a chunk is split into up to 64 fragments of the same size, except the last, with the same ID, SEQ from 0 and
MD = 1 in all but the last one. Each fragment is sent when the previous one is finished. The longest message is a limit of each implementation.

**Acknowledgement.** With RET = 1 the destination answers with a chunk OPT 1, the same ID, SEQ and ATT, and 5 bytes of payload: the OPT and the CTR that it acknowledges.
The origin must check both, so that a recorded acknowledgement cannot confirm another message with the same ID.

An acknowledgement of a fragment says that its sender keeps that one **and all the ones before**. A destination that does not have them, because it restarted or because it waited too long, must not
acknowledge: the origin would believe that the message arrived. With several destinations and URG = 0 this is asked only of the first one. The time that an incomplete message is kept must take into account that,
with a duty cycle, minutes can pass between two fragments. An incomplete message may give its place to a new one once its origin has had time for all its attempts.
With several destinations, each one answers in its own time slot, in the order of the list. The origin goes on when the first
destination acknowledges or, if URG = 1, when all have.

**Retransmission.** The origin repeats with ATT increased, up to 6 attempts. The waiting time comes from the round trip measured for
each destination (mean plus four deviations); while there is no measurement, from the time on air and number of hops. It
doubles with each attempt, up to eight times. From the fourth attempt it must look for another path: the route to that destination, and only that one, is no longer valid.

### 7.1 Typed messages

OPT 6 is a message like those of OPT 0, whose content starts with 2 bytes: its *type*, which says how to read the rest.

| Type | Use |
|---|---|
| `0x0000` | Not valid |
| `0x0001`, `0x0002` | [ARIS Data](../build/data.md): measurements and commands |
| `0x0003`–`0x00FF` | Reserved for this standard |
| `0x0100`–`0xFEFF` | Private formats, in blocks given to [each manufacturer](manufacturers.md) |
| `0xFF00`–`0xFFFF` | Experiments |

A node that does not know a type must deliver it as such or ignore it, but must acknowledge and forward it like any other. Implementations before 2.2 forward
these messages, and neither deliver nor acknowledge them.

## 8. Couriers

A courier carries messages between two networks with no radio contact. The message, a chunk OPT 3 for everyone with RET = 1, starts with:

| Bytes | Content |
|---|---|
| 4 + 6 | Network and address of the origin |
| 4 | Destination network |
| 1 | 0 |
| 2 | Tag that identifies the message for its origin |
| 6 | Final destination |

1. A courier that belongs to the destination network and has room acknowledges, and from then on is responsible for the message. Each fragment
   must be acknowledged only by who has all the ones before, so that whoever acknowledges the last one has the whole message. If nobody goes on with it, the origin may start again from the first fragment, with the same ID and tag.
2. In the destination network it sends the same content, OPT 3, to the final destination, until it is acknowledged.
3. The destination drops repeated messages, which different couriers may bring.

Origin and courier keep trying for 24 hours, with ever longer pauses of up to 10 minutes, and try at once when they meet a suitable neighbour.

The courier decrypts and encrypts again: it can read the messages that it carries, and must be as trusted as any node of both networks.

## 9. Compatibility

Versions 1 and 2 have the same outer structure. They use AES-128 in ECB mode without authentication, so a version 3 node must not deliver
them unless expressly configured to, and must mark them as not authenticated. The signature byte in those versions is the last byte of the key.

## 10. Test vectors

[`test-vectors/v3.json`](https://github.com/aris-radio/documentation/blob/main/test-vectors/v3.json) has a chunk as sent by its origin and by a relay.
[`verify.mjs`](https://github.com/aris-radio/documentation/blob/main/test-vectors/verify.mjs) opens both with the cryptography of Node.js. They are
[explained byte by byte](test-vectors.md).
