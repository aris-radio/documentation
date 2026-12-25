<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="src/images/logo-dark.svg">
    <img src="src/images/logo-light.svg" alt="ARIS Radio" width="320">
  </picture>
</p>

<p align="center"><b>Devices that talk to each other by radio, without Internet, operators or gateways.</b><br>
The book of an open standard. Free to read, to use and to build.</p>

<p align="center"><a href="https://aris-radio.github.io/documentation/"><b>Read the book</b></a> ·
<a href="https://aris-radio.github.io/arisr-live/">Try the network in your browser</a></p>

![A cannot reach C. B, in the middle, receives the message and passes it on](src/images/hop.svg)

## What ARIS Radio is

An open standard, and what is needed to use it: protocol, firmware, boards, programs and a book. It is for short messages, with a few numbers or some text, between devices that have no Internet or cannot
depend on it: sensors in the field, gates and pumps, alarms, orders to a group of machines.

| | |
|---|---|
| **Who can use it** | Anybody, also to earn money. Nothing to sign and nothing to pay |
| **Who can manufacture** | Anybody, from the specification or from our boards, respecting [their licences](https://aris-radio.github.io/documentation/inside/manufacturers.html). The legal declarations of the product are the maker's |
| **What is sold** | Finished boards of the family, Nano, Mini, Classic and Edu, once built and measured: [what is available now](https://aris-radio.github.io/documentation/status.html). Never the protocol, a subscription or your data |
| **Who looks after it** | The ARIS Alliance, with a mark for the products of other makers that pass its tests |

[The long answer](https://aris-radio.github.io/documentation/about.html)

## Three doors

| | For you if | You will end up with |
|---|---|---|
| **[1. Start here](https://aris-radio.github.io/documentation/start/message.html)** | You have never touched a radio, or never programmed | Two nodes that talk, and a mailbox that tells you when it is opened. Or the same in the browser, without buying anything |
| **[2. Build with ARIS](https://aris-radio.github.io/documentation/build/overview.html)** | You make things with Python, C or Arduino | A network planned, measured and working with your own programs |
| **[3. Inside ARIS](https://aris-radio.github.io/documentation/inside/protocol.html)** | You want to implement it, port it, build boards or doubt everything | The full specification, the reasons behind it and the test vectors |

## State of the project

What has been checked in each part, and what comes next, is on [one page of the book](https://aris-radio.github.io/documentation/status.html).

Have you tried it on real boards? [Tell us](https://github.com/aris-radio/documentation/issues), also if it went wrong. It is what the project needs most.

## In this repository

| | |
|---|---|
| `src/` | The pages of the book |
| `listings/` | The programs that appear in it |
| `test-vectors/` | Encoded chunks to check another implementation |
| `conformance/` | A program that examines how a device behaves, rule by rule |
| `legacy/` | [Where the project comes from](legacy/README.md): the thesis of 2026 |

To build the book: `mdbook serve --open`, with [mdBook](https://rust-lang.github.io/mdBook/) 0.5.4.

Text and pictures under [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/). Programs in `listings/`, `tools/` and `test-vectors/` under GPL-2.0-or-later. The documents in `legacy/` belong to their author.
