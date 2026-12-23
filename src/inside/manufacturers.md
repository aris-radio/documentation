# For manufacturers

You can make and sell ARIS devices today. You do not have to ask, register or pay.

| You want to | You need |
|---|---|
| Implement the protocol in your own product | Nothing. The [specification](protocol.md) is free |
| Use our code | To respect its licence, GPL-2.0-or-later |
| Make our boards, or your version of them | To respect their licence, CERN-OHL-S-2.0: publish your changes |
| Say *"works with ARIS"* because it does | To be true |
| Call it ARIS, use the logo, or the mark **ARIS Certified** | The certification described below |

## What you can change

The standard leaves room for each maker, so that nobody has to break it.

| Yours | Everyone's |
|---|---|
| Messages with your own type, `0x0100` to `0xFEFF` | Format of the chunk, signature and encryption |
| [Private quantities](../build/data.md), 192 to 255 | Meaning of the common quantities |
| Region, power, role, periods | Rules of counters, keys and repetitions |
| Your radio, with its own profile | The profiles LoRa and FSK50 |
| Board, case, application, price | |

**Your number.** Private types are given in blocks, so that two makers never use the same one. The register is
[`manufacturers.json`](https://github.com/aris-radio/documentation/blob/main/manufacturers.json): ask for a block with a pull request. It is
free, and it says nothing about the quality of your product. Until then use `0xFF00` to `0xFFFF`, but never in something you sell.

## ARIS Alliance Certified Manufacturer

> **Proposal.** The programme is not open: the ARIS Alliance is not a legal entity yet, and nobody can certify a product today. We publish it so that
> manufacturers can say what they think in [Discussions or issues](https://github.com/aris-radio/documentation/issues).

A person who buys two devices with the mark **ARIS Certified** should be able to trust that they understand each other. For that, a product
would have to pass this before it is sold with the mark:

1. **Protocol.** A public set of tests against a reference node.
2. **Data.** The common quantities mean what the table says.
3. **Radio.** Power, channel and duty cycle within the profile it declares.
4. **Security.** A way to receive reports of vulnerabilities, and a commitment to correct them.
5. **Law.** Your own declarations (CE, FCC…). ARIS Certified does **not** replace them.

What we want it to be: cheap for the small, free for schools and for the tests you run yourself, and with every rule in public.

## Test yours now

Without waiting for anybody:

* [Test vectors](test-vectors.md): your code must produce and open the same bytes.
* The [emulator](https://github.com/aris-radio/firmware-core/tree/main/emulation): two boards with our real firmware, and a serial port to talk to them.
* `arisr monitor`: each chunk of your device as another module hears it.
* `arisr range`: losses and repetitions between yours and ours.
