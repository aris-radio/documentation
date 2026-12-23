# Contributing

The general rules are in the [contribution guide](https://github.com/aris-radio/.github/blob/main/CONTRIBUTING.md) of the organisation. Here is where to start.

## What is most needed

In this order:

1. **Measurements on real radio.** Two boards and a morning are enough: [building the nodes](../start/first-boards.md), [measuring](../build/measuring.md).
2. **Someone who follows level 1 without knowing anything**, and tells us at which sentence they got lost.
3. **The SPI port of the host** [on a real board](../build/arduino.md).
4. **The serial port on Windows** with the C driver.
5. **A review of the [security](security.md)** by somebody who does it for a living.
6. **An independent implementation**, written only from the [specification](protocol.md). It is the best test that the text is complete.

## Where each thing goes

| It is about | Repository |
|---|---|
| Chunks, routes, encryption | [lib-protoarisr-c](https://github.com/aris-radio/lib-protoarisr-c) |
| The module: radio, storage, host interface | [firmware-core](https://github.com/aris-radio/firmware-core) |
| `arisr`, Python, C for the host | [lib-arisr-c](https://github.com/aris-radio/lib-arisr-c) |
| Boards | [hardware](https://github.com/aris-radio/hardware), [hardware-stm32f4xx](https://github.com/aris-radio/hardware-stm32f4xx) |
| The live page | [arisr-live](https://github.com/aris-radio/arisr-live) |
| This book and the specification | [documentation](https://github.com/aris-radio/documentation) |

## Changing the protocol

What goes through the air is the only thing that everybody shares, so it changes slowly:

1. An issue in *documentation* first: which problem, and why it cannot be solved above the protocol.
2. The text, the library and the test vectors change **together**.
3. An old node must be able to ignore what is new, or the version number goes up.

## Changing this book

```bash
git clone https://github.com/aris-radio/documentation.git
cd documentation
cargo install mdbook --version 0.5.4 --locked
mdbook serve --open
python3 tools/check-links.py
```

It needs Rust 1.88 or newer. The pages are in `src`, the pictures in `src/images`, and the programs in `listings`.

* **Every command and program must work as it is.** What is in `listings` is included in the pages, so that there is only one copy.
* Short sentences. One idea in each paragraph. After a command, what one should see.
* In level 1, no word without explaining it. If it needs explaining twice, it goes in [the glossary](../start/glossary.md).
* How far each part has come is said in one place only, [State of each part](../status.md). The other pages describe ARIS as a whole, and never give a calculated number as a measured one.
