# Relays, repeaters and couriers

![Node, relay, repeater and courier, with what each one does and which key it needs](../images/roles.svg)

All the modules have the same firmware. The role is one more setting.

| | Node | Relay | Repeater | Courier |
|---|---|---|---|---|
| Sends messages of its own | yes | no | no | yes |
| Delivers messages to its host | yes | no | no | yes |
| Passes on those of others | yes, unless `--relay 0` | yes | yes | yes |
| Knows routes | yes | yes | no | yes |
| Appears in `peers` | yes | yes | no | yes |

## Node

The default. It is enough for almost everything, because it also forwards. A network made only of nodes is a complete network.

## Relay

A node without a user. It announces itself, knows the routes and forwards along them, and is somewhere high up with power and no computer.

```bash
arisr --port /dev/ttyUSB0 config --net-a FARM --region EU868 --role relay
```

If you try to send from it, it refuses: `not possible in this role or state`. That is the difference with a plain node: nobody who connects to it can speak in its name by accident.

It does obey [changes of key](keys.md).

## Repeater

It repeats once each valid chunk of its network, for everybody. It does not announce itself, does not know routes and never opens a message.

```bash
arisr --port /dev/ttyUSB0 config --net-a FARM --region EU868 --role repeater
```

It is simpler than a relay, and worse in almost everything:

* It repeats always, also when it is of no use, and that takes up the channel.
* **Behind a repeater there are no routes.** HELLOs are not repeated, so nodes on one side do not learn about those on the other. Messages do get through, but shouted to
  the whole network.
* It has to be configured with the key too. It does not decrypt with it, but the signature by which it tells its network from others comes from there.
* It does not receive orders. After a [change of key](keys.md), somebody has to go and configure it.

Use a relay. Leave the repeater for a very particular case: a single obstacle, a few nodes on each side, and little traffic.

> [!TIP]
> In the [live network](https://aris-radio.github.io/arisr-live/), the scene *Relay and repeater* shows it. Click A: it has no route to D, and even so the message arrives.

## Courier

Two networks, two keys, and no radio contact between them. A courier belongs to both, and carries the messages.

![A hands the message to the courier; the courier travels; the courier delivers it to D in the other network](../images/courier.svg)

Examples: a boat between an island and the port, the van that visits two farms, a drone. Or, without moving, a module within reach of both networks.

### Configuring one

It needs both networks. Without the second, it refuses the role.

```bash
arisr --port /dev/ttyUSB0 config --net-a HILL --net-b LAKE --region EU868 --role courier
```

It asks for the two keys, one after the other.

With one radio, both networks must use the same frequency, bandwidth and SF. With a module that has a second radio, the network `net-b` uses it, and may have its own frequency with `--freq-b`, or [everything of its own](configuration.md#a-second-radio).

### Sending through it

From a node of HILL to a node of LAKE:

```bash
arisr --port /dev/ttyUSB1 send "water level 3.2 m" --to 46:c7:cc:09:33:2e --courier LAKE
```

<div class="see">

```text
handed to a courier
```

It means that a courier has it and answers for it, **not** that it has arrived. If no courier is near, the order waits. After 60 seconds the tool stops waiting, with `no result within 60 s`, but the module goes
on trying **for 24 hours**.

</div>

In the other network it arrives as any other message. In Python, `origin_net` says that it came from outside: `b"HILL"`.

### What to know before trusting it

* **It can read what it carries.** It decrypts with one key and encrypts with the other. It must be as trustworthy as any node of both networks.
* **It carries little.** A message takes one of its slots: 2 at a time with an STM32F103, 4 with an STM32F411. When it is full it does not accept more, and the origin waits for another opportunity.
* **What it carries is in RAM.** If it is switched off on the way, those messages are lost, and the origin already believes that they were handed over. For what matters, let the destination answer with another message.
* **There may be several.** If two bring the same message, the destination delivers it once.
* It tries for 24 hours, with pauses of up to 10 minutes, and at once when it meets the network that it needs.
