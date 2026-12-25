# Test vectors

If you write an implementation, this is how you know that it understands the others.

The file [`v3.json`](https://github.com/aris-radio/documentation/blob/main/test-vectors/v3.json) has the same message twice: as its origin transmits it, and as a relay passes it on. And
[`verify.mjs`](https://github.com/aris-radio/documentation/blob/main/test-vectors/verify.mjs) opens both with the cryptography of Node.js, without sharing a line with the C library. If two implementations written apart agree, it is not by chance.

```bash
node test-vectors/verify.mjs
```

<div class="see">

```text
chunk_from_origin: correct
chunk_from_relay: correct
```

</div>

If the bytes are right, go on with [the examination of its behaviour](conformance.md).

## The data

| | |
|---|---|
| Network ID | `a1150001` |
| Key | `00112233445566778899aabbccddeeff` |
| Origin, destination, relay | `02:41:52:49:00:01`, `…:02`, `…:03` |
| Counter, message number | 1000, 42 |
| Content | `hello` |

## Step 1: the keys

| Derivation | Result |
|---|---|
| CMAC(K, `01` `ARISR3-ENC` `00` `a1150001` `00 80`) | `0971f743e18c3097547dd384ddf00410` |
| CMAC(K, `01` `ARISR3-SIG` `00` `a1150001` `00 80`) | `493045cc88f3abe540e28029d1019b89` |

The signature byte is `49`. If you do not get this far, check your CMAC first with the four examples of RFC 4493.

## Step 2: the chunk of the origin

60 bytes:

```text
a1150001 8a9b929c 30000255 024152490001 024152490002 0385c240 d926
024152490003 000003e8 b75b8b2f07 3e62c76d1d01396d 00 3a4b a1150001
```

| Bytes | Field | Reading |
|---|---|---|
| `a1150001` | ID | The network |
| `8a9b929c` | ARIS | `41 52 49 53` plus `49` each one |
| `30000255` | CTRL | Version 3, one destination, OPT 0, no relay, fragment 0, RET = 1, message 42, MH = 1 |
| `024152490001` | O | Origin |
| `024152490002` | D | Destination |
| `0385c240` | CTRL2 | DL = 3, that is, 24 bytes; FEAT; SEC = 1; TTL = 7; attempt 0; NHP = 1; PAD = 1 |
| `d926` | CRCH | CRC of the 28 bytes before it |
| `024152490003` | NEXT | The relay |
| `000003e8` | CTR | 1000 |
| `b75b8b2f07` | Payload | `hello`, encrypted |
| `3e62c76d1d01396d` | TAG | |
| `00` | zeros | One, to reach 24 |
| `3a4b` | CRCD | CRC of those 24 bytes |
| `a1150001` | ID | End mark |

## Step 3: the encryption

| | |
|---|---|
| Nonce | `024152490001` `0000` `000003e8` |
| Associated data | `a1150001` `30000255` `00840000` `024152490001` `024152490002` |
| Tag | The first 8 bytes of the 16 |

The third part of the associated data is the one that causes most mistakes: it is `CTRL2 & 0x00FC0400`. Only what no relay may change is left.

## Step 4: the chunk of the relay

66 bytes. Compare it with the other one:

| Field | Origin | Relay |
|---|---|---|
| CTRL | `30000255` | `30010255`: FROM = 1 |
| R | | `024152490003` |
| CTRL2 | `0385c240` | `03858240`: TTL = 6 |
| CRCH | `d926` | `0471` |
| NEXT | `…03` | `…02`: the destination, already within reach |
| Payload and TAG | | **The same** |
| CRCD | `3a4b` | `e454` |

The payload and the tag have not changed by a single bit: the relay did not need to decrypt anything. The CRCs have, because NEXT and TTL are different.

## Things that a good implementation must refuse

* Any single bit changed, also with both CRCs corrected: the tag, or the signature, must fail. The exceptions are the hop fields: R, NEXT, TTL, FROM, NHP and ATT.
* The same chunk for the second time: it is an old copy.
* A chunk cut at any length, without reading a single byte beyond the end.
* An origin or a next hop that is a group address.
