# Security

## What version 3 gives

| Threat | Protection |
|---|---|
| Reading messages | AES-128-GCM |
| Altering content, origin, destination or message number | Authentication tag over all of them |
| Recording a chunk and sending it again | Counter and window for each origin |
| Malformed chunks | Every length checked before reading; tested with random input |
| Reading the key from the host port | Keys can be written, never read back |

## What it does not give

* **Metadata is visible**: addresses, sizes, times and network ID travel in clear.
* **One key for the network**: any member can read everything and pretend to be another member. A stolen module compromises the network.
* **The flash is not encrypted**. Whoever opens a module can take the key out over SWD unless read protection is enabled, and that
  protection in the STM32F1 is known to be weak.
* **Hop fields are not authenticated**: an attacker can alter R, NEXT or TTL and make a chunk get lost, not change what it says.
* **Jamming**: no radio protocol on one channel resists it.
* **Restart of a receiver**: the replay windows live in RAM. After a restart, a chunk recorded before could be accepted once. Applications
  that open doors should put a time or a number in their messages.
* **8 byte tag**: enough for the rate of a LoRa channel, shorter than the usual 16.
* **Public networks and versions 1 and 2** have no real protection.
* It has had **no external audit**.

## Rules for keys

1. Generate them at random (`arisr keygen`); never derive them from a word.
2. A different key for each network.
3. After losing a module, or erasing its flash by other means than the drivers of this project, change the key of the network. The drivers send a
   minimum counter that prevents repeating nonces; other tools may not.
4. There is no change of key over the air: it is done module by module.

To report a vulnerability, use *Report a vulnerability* in the Security tab of the affected repository, not a public issue.
