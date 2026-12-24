# State of each part

This is the only page that says how far along each part is. The rest of the book describes ARIS as a whole, with what is here and what is coming. Look here before you spend money, or if something has to work without fail.

| Part | Checked | Next step |
|---|---|---|
| Protocol and network | Unit tests, random input, simulated networks of up to 100 nodes | Measurements on real radio |
| Firmware for STM32F103 and STM32F411 | Published as a pre-release. The real binaries, two boards at a time, in an emulator, with models of the SX1276 and the SX1262. Two radios in one module, only with models in unit tests | Physical boards, SPI port of the host, power consumption |
| Programs for the host | Python and C against the emulated firmware, unit tests. The MQTT bridge, against a real broker with a simulated module | A physical module, the C driver on Windows, the Arduino example, a real Home Assistant |
| Nano, Mini, Classic, Edu and the reference design | Revision A designed. Electrical and design rules pass, by the tools. None built | Build them, tune the radio with instruments and measure them |
| Sale of boards | None on sale | After building and measuring them |
| CE, FCC and other declarations | None | With the boards that are sold |
| ARIS Alliance and *ARIS Certified* | [Proposal](inside/manufacturers.md#aris-alliance-certified-manufacturer), open to comments. Not a legal entity, and nobody can certify | Legal entity and public tests |
| Radio of our own, sleep mode, update by radio | Studied: [what is open](inside/history.md#still-open) | Measurements first |

Distances, and hours of battery, are calculated or simulated until there are measurements.

**Have you tried it on real boards?** [Tell us](https://github.com/aris-radio/documentation/issues), also if it went wrong. [What to write down](start/first-boards.md#what-to-write-down).
