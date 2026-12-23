# Security

## What version 3 gives

| Threat | Protection |
|---|---|
| Reading messages | AES-128-GCM |
| Altering content, origin, destination or message number | Authentication tag over all of them |
| Recording a chunk and sending it again | Counter and window for each origin; after a restart, a floor in permanent memory and a question to the origin |
| Recording an acknowledgement to hide a loss | It carries the counter of what it acknowledges |
| Malformed chunks | Every length checked before reading; tested with random input |
| Reading the key from the host port | Keys can be written, never read back |

## What it does not give

* **Metadata is visible**: addresses, sizes, times and network ID travel in clear.
* **One key for the network**: any member can read everything and pretend to be another member. A stolen module compromises the network until the key is changed.
* **The flash is not encrypted**. Whoever opens a module can take the key out over SWD unless read protection is enabled, and that
  protection in the STM32F1 is known to be weak.
* **Hop fields are not authenticated**: an attacker can alter R, NEXT or TTL and make a chunk get lost, not change what it says.
* **Jamming**: no radio protocol on one channel resists it.
* **Broadcasts around a restart**: nobody acknowledges them, so one sent less than 20 seconds before could be repeated once to a node that restarts in
  between and whose floor is ahead of the origin. Messages with acknowledgement are not affected.
* **8 byte tag**: enough for the rate of a LoRa channel, shorter than the usual 16.
* **Public networks and versions 1 and 2** have no real protection.
* It has had **no external audit**.

## Rules for keys

1. Generate them at random (`arisr keygen`); never derive them from a word.
2. A different key for each network.
3. After losing a module, or erasing its flash by other means than the drivers of this project, change the key of the network. The drivers send a
   minimum counter that prevents repeating nonces; other tools may not.
4. Give each module its own administration key (`arisr config --admin`) and keep the list in a safe place. If one is stolen, remove it from the list and
   run `arisr rekey`: the others move to a new key by radio. It stops being understood one hour later at most. Repeaters are changed by hand.

To report a vulnerability, use *Report a vulnerability* in the Security tab of the affected repository, not a public issue.
