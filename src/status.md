# State of each part

This is the only page that says how far along each part is. The rest of the book describes ARIS as a whole, with what is here and what is coming. Look here before you spend money, or if something has to work without fail.

| Part | Checked | Next step |
|---|---|---|
| Protocol and network | Unit tests, random input, simulated networks of up to 100 nodes | Measurements on real radio |
| [Conformance examination](inside/conformance.md) | Against our library, and against the firmware of an emulated Heltec V3. It finds 14 faults put on purpose in the library | An implementation of somebody else, a device through real radio, and the parts that it leaves out |
| Firmware for STM32F103 and STM32F411 | Published as a pre-release. The real binaries, two boards at a time, in an emulator, with models of the SX1276 and the SX1262. Two radios in one module, only with models in unit tests | Physical boards, SPI port of the host, power consumption |
| Firmware for the RAK4631 (nRF52840 with an SX1262) | Published as a pre-release. The real binary, two boards in an emulator | A physical board: loading it by USB, the radio, the crystal and the memory |
| Firmware for the Heltec WiFi LoRa 32 V3 (ESP32-S3 with an SX1262) | Published as a pre-release. Two boards in an emulator, with the radio on a serial port: the emulator has no pins for it | A physical board: the pins and the SPI of the radio, loading it, the light and the button |
| Programs for the host | Python and C against the emulated firmware, unit tests. The MQTT bridge, against a real broker with a simulated module | A physical module, the C driver on Windows, the Arduino example, a real Home Assistant |
| Nano, Mini, Classic, Edu and the reference design | Revision A designed. Electrical and design rules pass, by the tools. None built | Build them, tune the radio with instruments and measure them |
| Sale of boards | None on sale | After building and measuring them |
| CE, FCC and other declarations | None | With the boards that are sold |
| ARIS Alliance and *ARIS Certified* | [Requirements](inside/compliance.md) written, open to comments. Not a legal entity, and nobody can certify | Legal entity and public tests |
| Radio of our own, sleep mode, update by radio | Studied: [what is open](inside/history.md#still-open) | Measurements first |

**Known fault of version 2.4.2**, found by the conformance examination and corrected in the library: a chunk with extra bytes after its end is accepted, when it should be refused. The content is still protected by its tag, so nothing forged gets in.

**Known faults of version 2.4.1**, corrected in 2.4.2. Update if you have it:

* If a neighbour is heard but does not hear us, each message to it takes about 2 seconds more, although there is another way.
* Two long messages left half way block the reception of others for two minutes in the STM32F103.
* A message brought by two couriers can be delivered twice if there is much traffic in between.
* If the memory where the counter is kept is damaged, or if SAVE is used while the module transmits, the counter can go back: the others reject its messages, and a counter must never be used twice with the same key.
* With the monitor on, a message of almost the longest size can be lost on its way to the host.
* The drivers of C and Python can miss answers after a module restarts in the middle of one.

**Known faults of version 2.4.0**, corrected in 2.4.1. Update if you have it:

* **Do not use SF11 or SF12 in `EU868` or `AS923`.** A long chunk does not fit in the allowance of 1 %, never goes out, and holds back all the others without an error.
* A message of several fragments can be reported as delivered when it was not: if the destination restarts in the middle, with 2 KB at SF8 or slower and 1 %, or through couriers of different networks.
* A radio that hangs is not always recovered, and a module that does not find its radio when it starts does not look for it again. Restart it.
* A repeater can stop repeating after 25 days without traffic. Restart it.

Distances, and hours of battery, are calculated or simulated until there are measurements.

**Have you tried it on real boards?** [Tell us](https://github.com/aris-radio/documentation/issues), also if it went wrong. [What to write down](start/first-boards.md#what-to-write-down).
