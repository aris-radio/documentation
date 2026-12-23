# Simulator and emulator

There are three ways of running ARIS without radio. They look alike and answer different questions.

| | What is real | What is invented | Use it to |
|---|---|---|---|
| **Simulator** (`sim/` in lib-protoarisr-c) | Network, chunks, cryptography | Radio, distance, time | See how a network of up to 128 nodes behaves |
| **Live page** (arisr-live) | The same, in WebAssembly | The same | Explain, explore, look at a chunk |
| **Emulator** (`emulation/` in firmware-core) | **The binary** that is loaded in the chip | Microcontroller, radio chip, air | Check the firmware from end to end, and develop hosts without hardware |

None of them measures range, consumption or sensitivity. For that there is only the real thing.

## The simulator, in thirty lines

Three nodes in a row. The ones at the ends do not hear each other.

```c
{{#include ../../listings/three_nodes.c}}
```

With this repository and `lib-protoarisr-c` next to each other:

```bash
cd documentation
P=../lib-protoarisr-c
cc -std=c11 -DARISR_MAX_PEERS=128 -I$P/include -I$P/sim listings/three_nodes.c $P/sim/arisr_sim.c $P/source/*.c -o three_nodes
./three_nodes
```

<div class="see">

```text
range 4905 m, next hop from A to C: node 1
 31001 ms  node 0 transmits 60 bytes
 31120 ms  node 1 transmits 66 bytes
 31244 ms  node 2 receives a message after 2 hops
 31249 ms  node 2 transmits 60 bytes
 31364 ms  node 1 transmits 66 bytes
 31488 ms  node 0 knows that it arrived
chunks forwarded by B: 2
```

</div>

> [!WARNING]
> `-DARISR_MAX_PEERS=128` is not optional. `arisr_sim.h` assumes it, and the library has 24 by default. Without it, both sides disagree on [the size of a node](architecture.md#limits), and the program compiles, runs and gives wrong numbers.

The same seed always gives the same result. When you find a case that fails, write down its seed.

## What the radio model does

* **Loss with distance**, logarithmic: 31.5 dB at the first metre and from there the exponent that you choose. 2.00 is empty space, and 2.90, that of the tests, a place with obstacles.
* **Noise**: thermal, for the bandwidth of the region, with a noise figure of 6 dB.
* **Fading**: each reception varies at random.
* **Collisions**: two at the same time destroy each other, unless one is 6 dB stronger.
* **Half duplex**: whoever transmits does not hear.
* **CAD**: a node knows that the channel is busy if it would be able to hear whoever is speaking. That is why hidden nodes exist here too.

It does not model terrain, interference from other systems, antennas, or drift of the crystals.

## The tests

```bash
git clone https://github.com/aris-radio/lib-protoarisr-c.git
cd lib-protoarisr-c
make -j test
```

<div class="see">

A line for each suite, `100 nodes: 56/56 delivered within 8 s, 10 retransmissions` among them, and at the end:

```text
all 29 suites passed
```

</div>

They run with AddressSanitizer and UndefinedBehaviorSanitizer: an access out of place stops the test. `test/test_v3.c` is also the best collection of examples of the simulator.

## Two real binaries in the emulator

[Renode](https://renode.io) runs the binary of the module, instruction by instruction. The project adds models of the SX1276 and the SX1262, and joins two boards through the air. You need Renode 1.16 or newer, `pyserial` and
`lib-arisr-c` next to `firmware-core`.

```bash
cd firmware-core
emulation/run.sh f411 ../firmware-stm32f4xx/bin/*.elf
```

It configures both boards, sends messages, long ones too, restarts one, changes the key by radio, and ends with `emulation test passed`. With `f103` and its binary, the same for the other chip.

### As two modules on your table

With `KEEP=1` the boards stay on after the test, on two network ports. The `arisr` command and your programs use them like a serial port:

```bash
KEEP=1 emulation/run.sh f411 ../firmware-stm32f4xx/bin/*.elf
arisr --port socket://127.0.0.1:3401 info
arisr --port socket://127.0.0.1:3402 listen
```

With `f103`, the ports are 3411 and 3412. Almost all the answers in this book come from here.

What the emulator does not have: SPI in slave mode, so the [SPI port of the host](../build/arduino.md) remains untested; the real timing of the radio; and power consumption.

## The live page on your computer

```bash
git clone https://github.com/aris-radio/arisr-live.git
cd arisr-live
npm install
npm run dev
```

`npm test` runs each scene without a browser, and checks that the decoder of the page, written from the specification, reads each chunk exactly as the C code does.
