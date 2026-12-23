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
* Simulator, emulation of the firmware, fuzzing, continuous integration
* Driver for computers and web page

## Still open

* Build the board, tune its radio, measure range and consumption, certification
* Change of key over the air, a key for each pair of nodes
* Frequency negotiation (bits NEG and FREQ), more than one channel
* Update of the firmware by radio
* Low power operation: today the receiver is always on

## Contradictions resolved

| Text | Decision |
|---|---|
| Annex A gives SEQ 8 bits and ID 5; the specification and the code, 6 and 7 | 6 and 7 |
| DEST = 0 described as invalid; code and captures use it for one destination | DEST counts the additional destinations |
