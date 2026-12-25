# Compliance: requirements for third parties

What a board or a device of another maker has to meet to be **verified by the ARIS Alliance** and carry its seal.

You do not need this to use ARIS, nor to manufacture and sell: [anybody can](manufacturers.md). It is needed for the seal and for the words **ARIS Certified**. The aim is that a person who buys two devices with the
seal can trust that they understand each other.

The verification is **for one model and one version of the protocol**, not for a brand. When it takes products is in [State of each part](../status.md).

The words *must* and *should* have the meaning of RFC 2119.

## 1. Marking

Every unit **must** carry these three things, together and in this order:

| | What | Example |
|---|---|---|
| 1 | **Seal of the ARIS Alliance** | [`alliance-seal.svg`](https://github.com/aris-radio/.github/blob/main/brand/alliance-seal.svg) |
| 2 | **Model**, with its revision. The same name as in the list of verified products | `FIELD-1 rev B` |
| 3 | **Version of the protocol** with which it was verified | `ARIS v3` |

![On the product: the seal, the model FIELD-1 rev B, and ARIS v3. In documents: the logo with the name](../images/compliance-label.svg)

* **Where.** On the board, or on the case if the board cannot be seen. In copper, silkscreen, laser or a label that does not come off by hand.
* **The seal** is at least 12 mm wide, so that its letters can be read and made: at that size they are 1 mm high, with lines of 0.18 mm. In one colour, whole, without stretching or adding anything to it.
* **If it does not fit** on the board: model and version on the board, and the three together on the packaging and in the manual.
* **The version** is that of the protocol, not that of your firmware. It is written `ARIS v` and the number.
* The name of the maker, and a serial number or a date of manufacture, **must** be on the product or its packaging, so that a faulty batch can be found.
* The seal **must not** suggest that the ARIS Alliance made the product, nor that it replaces the legal marks.

### Which logo goes where

| Logo | Where | Who can use it |
|---|---|---|
| **Seal**, with the word *Certified* | Boards, products and their packaging | Only the verified model |
| **Name**, [`alliance-name-light.svg`](https://github.com/aris-radio/.github/blob/main/brand/alliance-name-light.svg) or [`-dark`](https://github.com/aris-radio/.github/blob/main/brand/alliance-name-dark.svg) | Documents: the manual, the verification report, the letters of the Alliance | The Alliance, and the maker in the documents of a verified model |
| **Symbol of ARIS Radio** | The boards of the project | The project |

> [!IMPORTANT]
> Our designs carry the symbol of ARIS Radio, which says who makes them. If you make them, or a version of them, **take it off** and put your own mark. The licence of the boards covers the design, not the logos.

## 2. Protocol

- [ ] It **must** pass the [test vectors](test-vectors.md): the same bytes, in both directions.
- [ ] It **must** exchange messages in both directions with a reference node: to one, to several and to everybody, acknowledged, and long ones in several chunks.
- [ ] It **must** forward for the others if it says that it is a relay, and respect [its role](protocol.md#3-roles).
- [ ] It **must** ignore what it does not know in the reserved fields, and never give them a meaning of its own.
- [ ] Its own messages **must** use its [block of types](manufacturers.md#what-you-can-change).
- [ ] What it measures or obeys **must** use [ARIS Data](../build/data.md) if there is a common quantity for it.

## 3. Radio

- [ ] It **must** offer at least one of the common profiles, LoRa or FSK50, and say which in its manual.
- [ ] It **must** respect the power, the channel and the time on the air of [each region](../build/regions.md) that it declares. The user cannot go over them with a normal setting.
- [ ] Power and harmonics **must** be measured on the finished product with its antenna, and the report given with the application.
- [ ] The band **must** be marked on the product or its packaging: `868 MHz`, `915 MHz`.

## 4. Security

- [ ] Each unit **must** have its own address, and no unit may leave the factory with a network key shared with others.
- [ ] A counter **must** never repeat with the same key, not even after cutting the power. It is tested by cutting it.
- [ ] It **must** reject altered and repeated chunks.
- [ ] The key **must not** be readable through the host port or shown in full on a screen.
- [ ] There **must** be a public address to report vulnerabilities, and a date until which there will be corrections.
- [ ] There **must** be a way to update the firmware, even if it is with a cable.

## 5. Documents

- [ ] A manual with the model, the regions, the profiles, the consumption, and how to put it in a network and take it out of one.
- [ ] The **legal declarations** of each country where it is sold: CE, FCC or others. They are the maker's. The verification of the ARIS Alliance does **not** replace them.
- [ ] The sources, if it uses our code or our boards, as [their licences](manufacturers.md) say.
- [ ] Every figure of range or battery with the conditions in which it was measured.

## How a model is verified

1. **Test it yourself** with this page. The [conformance examination](conformance.md), the [emulator](https://github.com/aris-radio/firmware-core/tree/main/emulation), `arisr monitor` and `arisr range` are free.
2. **Send the application**: model, revision, version of the protocol, results, reports and a picture of the marking.
3. **The ARIS Alliance repeats the tests** on real units and answers in writing, with what fails if something does.
4. **The model enters the public list**, and can carry the seal.

## Afterwards

| If you change | You have to |
|---|---|
| Colour, case without effect on the antenna, an equivalent part | Nothing |
| Firmware, without touching protocol, radio or security | Test it yourself and keep the results |
| Radio, antenna, power, protocol or security | Verify it again, with another revision |
| To a new version of the protocol | Verify it again. The units already sold keep their mark: it says which version they speak |

The seal is withdrawn from a model that stops complying, or that has a serious vulnerability without correcting. The maker is told first and has time to put it right.

## In one glance

- [ ] Seal of the ARIS Alliance, model and version of the protocol, together on the product
- [ ] Protocol tested against the vectors and against a reference node
- [ ] Radio within the limits, and measured
- [ ] Own address, own key, counters that do not repeat
- [ ] Manual, legal declarations and an address for vulnerabilities

Something is missing, or too much? [Say so](https://github.com/aris-radio/documentation/issues).
