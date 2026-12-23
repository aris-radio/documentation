# Frequencies: which one, and whose

*Rules checked on 24 December 2026. They are those of Europe, and of Spain where it says so. This is not legal advice.*

## What ARIS uses today

In Europe, **868.3 MHz**. With `--region`, the module moves to the band of another part of the world: the [seven regions](regions.md) go from 433 to 923 MHz. The chips are the SX1276 and the
SX1262, and each one does **two** modulations: LoRa, the one we use by default, and FSK, which is not LoRa. Our [FSK50](../inside/radios.md) uses the second one.

So "it has a LoRa chip" does not mean "it speaks LoRa": it is a radio with two languages.

## One device, several bands

Each band is good at something. The laws of physics are the same for everybody: with the same power and simple antennas, **a lower frequency goes further, and a higher one has room for more data**.

| Band | Allowed in Europe without a licence | Loss against 868 MHz | Good for | In ARIS |
|---|---|---|---|---|
| 169.4 to 169.475 MHz | 500 mW, 1 % of the time | 14 dB less | Very far, very little data | Idea. The SX1276 reaches this frequency, but its usual modules do not, and an antenna measures 44 cm |
| 433.05 to 434.79 MHz | 10 mW, 10 % | 6 dB less | Through walls and plants | `--region EU433`, with a module and an antenna for that band |
| **868.0 to 868.6 MHz** | 25 mW, 1 % | 0 | Sensors, everyday use | **By default** |
| **869.4 to 869.65 MHz** | **500 mW, 10 %** | 0 | Orders to many, far away | Proposal: see [orders from afar](../inside/long-orders.md) |
| 2400 to 2483.5 MHz | 10 mW, no limit of time | 9 dB more | Near and fast | Idea. Needs another chip |

The limits of power up to 870 MHz are of radiated power (ERP) and come from the
[table of the CEPT](https://docdb.cept.org/document/845) for devices of any use. The antenna is for one band only: changing `--region` without changing the module and the antenna can damage the radio.

A module with two radios can be in two bands at once. Today both must use the same modulation.

## Can ARIS have a frequency of its own?

**Not one for all the ARIS devices of the world.** Nobody sells that. These are the three real ways:

| | Common use | Private use | Buying a band |
|---|---|---|---|
| Who else is there | Everybody | Nobody, in your zone | Nobody, in the country |
| Who gives it | Nobody: it is free | The State, to one holder, for a place and a power | The State, normally by auction |
| Good for | **A product that anybody buys and switches on** | One company, one port, one mine, one event | Mobile operators |
| Protected from interference | No | Yes | Yes |

ARIS is a standard for devices of any maker, so it has to live in the first column. A licence belongs to whoever has it, not to a protocol, and would oblige every buyer to ask for one.

What an ARIS network can do is use a licensed frequency if **its owner** has one: `--freq-a` accepts it. The device then has to be approved for that frequency and power.

### How a private one is asked for in Spain

The [General Telecommunications Law](https://www.boe.es/buscar/act.php?id=BOE-A-2022-10757) says that private use for your own service needs an *autorización individual*, and that to give service to others it needs a
*concesión*, for which you have to be an operator. In both cases:

1. You choose a band that the [national table (CNAF)](https://www.boe.es/buscar/act.php?id=BOE-A-2026-15661) keeps for that use. You cannot ask for any frequency you like.
2. A technical project goes in with the application: place, power, antennas.
3. The Secretary of State for Telecommunications answers. The law gives it six weeks, more if other countries have to agree.
4. There is a fee to apply and another for the reserve of the frequency. Ask for the amount before you begin.
5. In general it lasts until 31 December of its fifth year, and can be renewed.

[The page of the Ministry](https://digital.gob.es/telecomunicaciones-infraestructuras-digitales/areas-interes/espectro-radioelectrico/informacion-general/uso-espectro-radioelectrico/privativo) explains the procedure.

### What does belong to ARIS

On a shared frequency, what makes a network yours is not the frequency. It is that nobody else's device understands it: the sync word tells an ARIS radio which chunks to look at, the name of the network separates
yours from the neighbour's, and the key closes it. That needs no permission from anybody.

## Space

There are two very different things under that name.

**A node on the ground that talks to a satellite at 868 MHz.** Since June 2025, the [ECC Decision (25)02](https://docdb.cept.org/document/28652) lets devices of common use in 862 to 870 MHz talk to satellites, with the
same power and time as always. The satellite must be registered with the ITU and meet limits on how strongly it transmits. Each country decides whether it applies the Decision. It is the shortest way to space for ARIS,
because the radio on the ground is the one that it already has.

**A link at 8 GHz.** The band from 8025 to 8400 MHz is where satellites that observe the Earth send down their images. Three things to know before dreaming with it:

* It loses **19.5 dB** more than 868 MHz over the same distance with simple antennas: 90 times less signal. What makes up for it is a dish, which has to follow the satellite.
* It is not of common use. It needs a licence, and the satellite a filing at the ITU.
* **Aircraft may not transmit in it** (note 5.463 of the Radio Regulations). A drone is one.

| From a satellite at 550 km, 1 W, 30° over the horizon | 868 MHz | 8.2 GHz |
|---|---|---|
| Distance | 993 km | 993 km |
| Loss in empty space | 151 dB | 171 dB |
| Change of frequency by its speed (Doppler), at most | ± 20 kHz | ± 191 kHz |
| What it can carry | Short messages, with a simple antenna | With a 60 cm dish that follows it, some 900 kbit/s. With a simple antenna, some 200 bit/s |

*Calculated, not measured: antenna of 6 dBi on the satellite, 3 dB of other losses and 3 dB of margin.*

**Nothing of ARIS works in space today.** The network was not made for a node that passes over in ten minutes, although the [courier](roles.md#courier), which keeps a message until it finds whom to give it to, is
the right piece to begin with.
