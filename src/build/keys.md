# Keys, and changing them by radio

## The three rules

1. **Random.** `arisr keygen`, and never a word or a date. The key has 128 bits, and a guessable one has far fewer.
2. **One for each network.** The one of your home is not the one of the workshop.
3. **Written down where nobody else looks.** A module never gives a key back. If you lose the note, you have to configure everything again.

Everybody in the network has the same key. It means that any node can read everything, and also pretend to be another. If you need two groups that do not read each other, make two networks.

## If one is stolen

A module in the street can be taken, and from its memory the key can be extracted with some skill. Then the thief can read and send.

The way out is to change the key in all the others. Doing it by hand means visiting them one by one. For that there is the change by radio, **which has to be prepared beforehand**.

## Preparing the modules

Each module can have, besides the key of the network, a key of its own called **administration key**. Only you and that module know it.

```bash
arisr keygen
arisr --port /dev/ttyUSB0 config --admin
```

Generate a different one for each module, and paste it when it asks. Then write a line for each one in a file, for example `modules.txt`:

```text
# address          administration key
46:c7:cc:09:33:2e  9d41c07be8f2a6350b7e91d4c8a2f603   # greenhouse
7a:10:3c:55:e2:91  51f8e30a9c7d24b6e0a43f1b8d95c27e   # pump
```

The module from which you will give the orders does not need to be there. This file opens every module: **keep it as safe as the key of the network**, and off the computer that is always on.

## Changing it

Take out of the file the line of the lost module. Generate the next key, and from any node of the network:

```bash
arisr keygen
arisr --port /dev/ttyUSB0 rekey modules.txt
```

<div class="see">

It asks for the next key, and says one by one:

```text
46:c7:cc:09:33:2e has the next key
7a:10:3c:55:e2:91 has the next key
changed: the modules follow as soon as they hear it
```

</div>

If one does not answer, **nothing changes** and the network goes on as it was:

```text
46:c7:cc:09:33:2e DOES NOT ANSWER

The key has not changed. Run it again when they answer, or with --leave-out to go on without them.
```

Run it again as many times as necessary: those that already had the next key simply confirm it. `--leave-out` goes ahead, and the silent ones will have to be configured by hand. `--tries` changes how many times each one is asked, 3 by default.

## What happens on the air

![Phase 1, each module receives the next key; phase 2, one starts using it and the rest follow; phase 3, the previous key is forgotten](../images/rekey.svg)

The network does not stop at any moment. For one hour, each module understands both keys, and answers each one with the key with which it was spoken to. After that, whoever did not get the next key can neither read nor send.

* Relays obey, and couriers too.
* **Repeaters do not**: they do not receive messages. Configure them by hand.
* A module that was switched off and already had the next key changes as soon as it hears the network.
* In a courier, each network is changed separately. Say which with `--net 0` or `--net 1`, and end one before starting the other.

## From Python

```python
with Module("/dev/ttyUSB0") as m:
    if m.set_key(next_key, to="46:c7:cc:09:33:2e", admin_key=admin):
        m.set_key(next_key)          # this module too
        m.use_key()                  # from here on, there is no way back
```

`next_key` and `admin` are `bytes` of length 16.

## The counter and the clock

Each chunk carries a counter that must **never** repeat with the same key. If it did, the encryption would be broken for those two messages. The module takes care: it notes in its permanent memory how far it has reserved, before using it.

There is one case that it cannot solve alone. You erase the whole memory of a module and give it the same key again: it would begin to count from zero. So each time that you configure a network, the drivers send the lowest counter that it may use, calculated from the date: four for each second since 1
January 2026. A network does not spend them so fast.

What it means for you:

* The clock of the computer with which you configure must be right.
* A host **without a clock**, such as an Arduino, cannot send it. In that case do not give an old key to an erased module: change the key.
* Other tools of your own that talk to the module must send [item 14](host-interface.md#configuration-items).

What all this protects, and what it does not, is in the [security model](../inside/security.md).
