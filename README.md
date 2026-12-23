# ARISR documentation

ARISR is a radio protocol for messages between devices over LoRa, without Internet, operators or gateways. This repository
says how it works; the code is in the other repositories of [aris-radio](https://github.com/aris-radio).

| Document | For |
|---|---|
| [PROTOCOL.md](PROTOCOL.md) | The specification of version 3: write a compatible implementation from it |
| [ARCHITECTURE.md](ARCHITECTURE.md) | How the pieces fit, and how to go from the source to two modules that talk |
| [SECURITY.md](SECURITY.md) | What the protocol protects, what it does not, and the rules for keys |
| [FIRST-RADIO.md](FIRST-RADIO.md) | Two development boards: wiring, first contact, measuring range |
| [THESIS.md](THESIS.md) | From the thesis to this implementation: what was done, changed or left out |
| [test-vectors/](test-vectors/) | Encoded chunks to check another implementation |

See it working in [arisr-live](https://github.com/aris-radio/arisr-live).

## State of the project

| Part | Checked | Not checked |
|---|---|---|
| Protocol and network | Unit tests, fuzzing, simulated networks of up to 100 nodes | Real radio links |
| Firmware F103 and F411 | The real binaries, two boards at a time, in an emulator | Physical boards, SPI host port, power consumption |
| Board, revision A | Electrical and design rules, agreement with the schematic | Never built: radio matching, output power, harmonics, certification |
| Host driver | Against the emulated firmware (Linux), unit tests | Windows, Arduino example |

Text under [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/); `test-vectors/verify.mjs` under GPL-2.0-or-later.
