# What ARIS Radio is

ARIS Radio is a project that writes an open standard and gives it away: a common language for small devices to talk by radio, whoever made them. It also makes what is needed to use it: firmware,
boards, programs, a simulator and this book.

It began in 2022 with a need of a drone swarm: [telling the same thing to all of them at once](inside/history.md).

| Name | What it is |
|---|---|
| **ARIS Radio** | The project, and its [organisation on GitHub](https://github.com/aris-radio) |
| **ARIS**, or ARISR in the code | The protocol: the rules that two devices follow to understand each other |
| **ARIS Data** | The common format of measurements and orders inside the messages |
| **ARIS Alliance** | The body that would look after the standard. **It is not a legal entity yet** |

## What the protocol is for

For short messages, with a few numbers or some text, between devices that have no Internet or cannot depend on it. It takes care of five things, so that nobody has to invent them again:

1. **Finding each other.** Nobody writes a list of devices.
2. **Getting there.** The devices in the middle pass the message on. If there is no way, a [courier](build/roles.md#courier) carries it.
3. **Knowing whether it arrived.**
4. **Keeping strangers out.** A network is an ID and a [key](build/keys.md). Whoever does not have the key cannot read, nor pretend to be one of its nodes.
5. **Meaning the same.** A temperature is a temperature, whoever made the thermometer.

Sensors in the field, gates and pumps, alarms, orders to a group of machines, places without coverage. It is not for voice, video, or anything on which a life depends.

## Who can use it

Anybody: a person at home, a school, a town council, a company that earns money with it. There is nothing to sign and nothing to pay.

| You take | You have to |
|---|---|
| The specification, to write your own program | Nothing |
| Our firmware or the protocol library | If you distribute it, changed or not, give its source under the same licence, GPL-2.0-or-later |
| Text or pictures of this book | Say where they come from (CC BY 4.0) |

And in all cases, respect [the rules of the radio](build/regions.md) where you are.

## Who can manufacture

Anybody too, and sell it at the price they want. You can design your own device from the specification, or start from [our boards](https://github.com/aris-radio/hardware) and publish your changes to them (CERN-OHL-S-2.0).
Nobody has to be asked.

Two things are different. **The legal declarations** of what you sell, such as CE or FCC, are yours. And **the name and the logo** as a mark of a product are kept for those that pass a test, which is still a proposal.
[For manufacturers](inside/manufacturers.md) has the details.

## What is sold, and what never will be

**Today, nothing.** The boards are designed, but none has been built or measured.

| | |
|---|---|
| **Free, always** | The standard, the firmware, the designs of the boards, the programs, the simulator and the book |
| **To be sold, when they have been built and measured** | Finished boards: [Nano, Mini, Classic and Edu](https://github.com/aris-radio/hardware) |
| **Never for sale** | Permission to use the protocol, a subscription to make your devices work, or your data: they do not pass through us |

The idea is that the project lives on those boards and on donations, which are not open yet either. Whoever buys one pays for a thing that is made and tested, not for the right to use it: anybody may make the same board and sell it.
