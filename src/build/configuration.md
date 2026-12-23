# Configuration

Everything is stored in the module and survives without power. `arisr config` changes only what you mention, saves it, and restarts the module.

```bash
arisr --port /dev/ttyUSB0 config --sf 9 --hello-s 120
```

<div class="see">

```text
saved, the module restarts
```

If one value is not valid, **nothing** is changed: `arisr: the module refused: invalid argument`.

</div>

## Every setting

| Command line | Python | Default | What it does |
|---|---|---|---|
| `--net-a ID` | `net_a=("ID", key)` | none | First network. Four characters, or eight hexadecimal digits. Without it, the radio stays off |
| `--net-b ID` | `net_b=("ID", key)` | none | Second network, for a [courier](roles.md#courier) |
| `--public-a`, `--public-b` | `net_a="ID"` | | That network has no key. **No protection at all** |
| `--region` | `region` | `EU868` | Frequency, bandwidth, power limit and duty cycle: [the regions](regions.md) |
| `--radio` | `radio` | `lora` | `lora` or `fsk50`: [which one to choose](../inside/radios.md). **Equal in the whole network** |
| `--sf` | `sf` | 7 | Only with LoRa. Spreading factor, 7 to 12. **Equal in the whole network** |
| `--power` | `power` | 14 | dBm, 2 to 20. The limit of the region rules |
| `--role` | `role` | `node` | `node`, `relay`, `repeater` or `courier`: [the roles](roles.md) |
| `--relay` | `relay` | 1 | A node passes messages on for others. 0 so that it does not |
| `--hello-s` | `hello_s` | 60 | Seconds between HELLOs, at least 5. Equal in the whole network |
| `--position LAT LON` | `position=(lat, lon)` | unknown | It is announced in the HELLO, encrypted if the network has a key |
| `--radio-b`, `--region-b`, `--sf-b` | `radio_b`, `region_b`, `sf_b` | `same` | The same three, for the [second radio](#a-second-radio) |
| `--freq-a`, `--freq-b` | `freq_a`, `freq_b` | that of the region | Another frequency, in Hz |
| `--mac` | `mac` | from the chip | Another address. The first byte must be even |
| `--admin` | `admin_key=…` | none | Lets you [change the key by radio](keys.md) |
| `--legacy` | `legacy` | 0 | Also delivers messages of versions 1 and 2, marked as not authenticated |

## A second radio

*From version 2.4. Tested with models of the two radios, not on real ones.*

If the module has two radios, the first carries network A and the second, network B. They need not be alike. This one hears orders from far away by LoRa, and talks with its neighbours by FSK:

```bash
arisr config --net-a BASE --region EU869 --sf 9 --power 20 --net-b TEAM --region-b EU868 --radio-b fsk50
```

What you do not mention is like in the first one, and `same` goes back to that. `arisr info` shows what differs.

* **Each one has its own time on the air** if their regions are different. In the same region, they share it.
* **Only one transmits at a time**, and while it does, the other one probably hears nothing: their antennas are side by side.
* **Nothing passes from one network to the other** by itself. That is the work of a [courier](roles.md#courier), or of your program.
* With a single radio, the module keeps these settings and does not use them: both networks go by the first one.

## The keys are not written in the command

`arisr config --net-a ARIS` asks for the key. If it were a part of the command, it would stay in the history of the terminal, and any other program could see it while it runs.

In a script, use environment variables. Each one replaces its question:

| Variable | Instead of the question for |
|---|---|
| `ARISR_KEY_A`, `ARISR_KEY_B` | The key of each network |
| `ARISR_ADMIN_KEY` | The administration key |
| `ARISR_NEXT_KEY` | The next key, in `arisr rekey` |

And `ARISR_PORT` saves you `--port`.

This prepares any number of modules with the same key, one after another, without showing it:

```bash
export ARISR_PORT=/dev/ttyUSB0
read -rs ARISR_KEY_A && export ARISR_KEY_A
arisr config --net-a FARM --region EU868 --sf 9
arisr info
```

## What must be equal, and what may differ

| Equal in all | May differ |
|---|---|
| Network, key | Role, power, position |
| Region, or at least frequency and bandwidth | Administration key: better a different one for each |
| Radio, and SF with LoRa | |
| Seconds between HELLOs | |

The last one is not a hard rule, but each node decides how long a route lives from **its own** period. If one speaks every ten minutes and another expects it every minute, its
routes expire between one HELLO and the next.

## Changing the radio or the SF of a network that works

Unlike the key, they cannot be changed by radio. On changing them, a node stops hearing the others until they change too. Begin with the farthest, and end with the one that you have at hand.
