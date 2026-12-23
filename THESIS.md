# From the thesis to this implementation

ARISR was born as the degree thesis of Zheng Lin Lei (2026). This page says what became of each part.

## Described in the thesis

| Topic | Now |
|---|---|
| Structure of the chunk, CTRL, CTRL2, CRC | Implemented, same positions. Versions 1 and 2 can be read |
| Encryption | ECB replaced by authenticated encryption: ECB shows which blocks are equal and lets anyone alter them |
| Stop and wait, RTT for each address | Implemented. The fixed wait of 30 ms was shorter than one LoRa transmission, so it is computed from time on air |
| Several destinations, urgent and not urgent | Implemented |
| Discovery, routes, relays, repeaters, couriers, ghosts | Implemented and simulated |
| STM32F1 prototype, STM32F4 module | Firmware for both, tested in an emulator |
| Board with SX1276, USB serial, SPI host, protections | Designed in KiCad, revision A, not built |

## Left as future work in the thesis, done here

* Authentication, protection against replay also after a restart, keys derived for each use
* Routing over several hops with repair, repetition at each hop
* Courier with custody of the messages
* Regions outside Europe and duty cycle
* Change of the network key by radio, leaving out a stolen module
* Simulator, emulation of the firmware, fuzzing, continuous integration
* Driver for computers and web page

## Still open

* Build the board, tune its radio, measure range and consumption, certification
* A key for each pair of nodes
* Frequency negotiation (bits NEG and FREQ), more than one channel. A module has one receiver: on another channel it stops hearing its
  neighbours, and routes depend on hearing them. Until there are measurements, split a crowded area in two networks with their own
  frequency and a courier with two radios
* Update of the firmware by radio. The image has 34 KB: about 200 chunks, 2.6 hours for each hop with SF7 and 1 % of duty cycle, 15 hours with
  SF9. The STM32F103 has no room for two images, so a failure would leave it dead; the STM32F411 has. It needs a boot loader tested on a real board
* Low power operation: the receiver is always on. A node that sleeps has to agree with a neighbour when to listen, and the
  gain can only be measured on a real board

## Contradictions resolved

| Text | Decision |
|---|---|
| Annex A gives SEQ 8 bits and ID 5; the specification and the code, 6 and 7 | 6 and 7 |
| DEST = 0 described as invalid; code and captures use it for one destination | DEST counts the additional destinations |
