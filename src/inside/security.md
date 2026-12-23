# Security model

> [!IMPORTANT]
> It has had **no external audit**. What follows is what the design intends and what the tests check. If you find a hole, use *Report a vulnerability* in the Security tab of the affected repository, not a public issue.

## Who is the attacker

Somebody with a radio, near, patient, who knows this book by heart. They can listen to everything, record it, alter it and transmit whatever they like, at any time. They do not have the key of the network.

Against that one, this is what version 3 gives:

| Threat | Protection |
|---|---|
| Reading messages | AES-128-GCM |
| Altering content, origin, destination or message number | Authentication tag over all of them |
| Recording a chunk and sending it again | Counter and window for each origin. After a restart, a floor in permanent memory and a question to the origin |
| Recording an acknowledgement to hide a loss | It carries the counter of what it acknowledges |
| Malformed chunks | Every length is checked before reading. Tested with random input |
| Reading the key from the host port | Keys can be written, never read back |

## What it does not give

* **Metadata is visible.** Addresses, sizes, times and network ID travel in clear. Who talks to whom, and when, is public.
* **One key for the network.** Any member can read everything and pretend to be another member. A stolen module compromises the network until the key is changed.
* **The flash is not encrypted.** Whoever opens a module can take the key out over SWD unless read protection is enabled, and that protection in the STM32F1 is known to be weak.
* **Hop fields are not authenticated.** An attacker can alter R, NEXT or TTL and make a chunk get lost, not change what it says.
* **Jamming.** No radio protocol on one channel resists it.
* **Broadcasts around a restart.** Nobody acknowledges them, so one sent less than 20 seconds before could be repeated once to a node that restarts in between and whose floor is ahead of the origin. Messages with
  acknowledgement are not affected.
* **8 byte tag.** Enough for the rate of a LoRa channel, shorter than the usual 16.
* **Public networks and versions 1 and 2** have no real protection.

If your case needs one node not to be able to deceive another, put a signature of your own inside the message.

## The keys, one by one

```text
network key K (16 bytes, random)
 ├── CMAC "ARISR3-ENC", network ID ──> encryption key
 └── CMAC "ARISR3-SIG", network ID ──> signature byte (the first one)

administration key A (16 bytes, one for each module)
 └── CMAC "ARISR3-ADM", 0          ──> key of the orders for that module
```

K never encrypts anything directly. If two networks had the same K by mistake, their encryption keys would still be different, because the ID takes part.

**The signature byte** is not a protection. It is a filter: 255 of 256 chunks from networks with the same ID and another key are discarded without any decryption. It is visible, and reveals nothing about K.

## The nonce

AES-GCM has a famous weak point: with the same key, the same nonce must **never** be used for two different contents. If it happens, the content of both is exposed, and tags can be forged.

Here the nonce is the address of the origin and its counter. So everything rests on two promises:

1. **No two nodes have the same address.** It is calculated from the unique number of the chip, and a coincidence is extremely unlikely. If you set your own with `--mac`, this promise is yours.
2. **No node repeats a counter.** Before using the counters up to a limit, the module writes that limit to flash. If the power goes, it starts from the limit. Some numbers are lost, and none is repeated.

A wiped flash breaks the second one. That is why the drivers send, with each network key, [a minimum counter calculated from the date](../build/keys.md#the-counter-and-the-clock).

Retransmissions keep the counter, and it is safe: the content and the authenticated fields are the same. What changes at each hop (R, NEXT, TTL, ATT) is outside the tag.

## Old copies

Each receiver remembers, for each origin, the highest counter that it accepted and which of the 64 before it. What is repeated or too old is refused.

It is in RAM. What happens after a restart, when that memory is gone, is the subtlest part of the protocol, and it is explained in [Freshness](network.md#freshness).

## Orders by radio

A change of key goes with three locks. The chunk is encrypted with the key of the network. The order inside, with the administration key of **that** module. And it carries a number that must be greater than that of the last one obeyed, stored in flash, so that an
old order does not work.

Consequences: a node that has the network key and no administration key cannot change anything. And one administration key only opens one module.

## Rules for keys

1. Generate them at random (`arisr keygen`); never derive them from a word.
2. A different key for each network.
3. After losing a module, or erasing its flash by other means than the drivers of this project, change the key of the network. The drivers send a minimum counter that prevents repeating nonces; other tools may not.
4. Give each module its own administration key (`arisr config --admin`) and keep the list in a safe place. If one is stolen, remove it from the list and run `arisr rekey`: the others move to a new key by radio. The stolen one stops being understood one
   hour later at most. Repeaters are changed by hand.

## How it is checked

The suite of [lib-protoarisr-c](https://github.com/aris-radio/lib-protoarisr-c) has the published vectors of CMAC (RFC 4493) and of GCM, random input against the decoder, and attacks as tests: altering each byte with the CRC corrected, repeating chunks now, after a restart and after the node has been forgotten,
and old acknowledgements and orders. In the [live network](https://aris-radio.github.io/arisr-live/), the *Attacker* scene lets you try two of them by hand.
