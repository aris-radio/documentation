# Radios: LoRa, FSK and yours

*Since version 2.2.*

ARIS is not LoRa. The SX1276 and the SX1262 are sold as "LoRa chips", but they also do FSK, which is open and which chips of many makers do. LoRa is one way of moving its chunks through the air, a very good one for distance, but it belongs to one company. The
network, the security and the messages of ARIS do not depend on it.

## Where we are

| Step | State |
|---|---|
| Protocol that does not depend on the radio | Done, tested in simulation |
| Open modulation (FSK) on the same chip, without LoRa | Done, tested with the real firmware in an emulator. Not measured on the air |
| The same two profiles on a second chip, the SX1262 | Done from version 2.3, tested with the real firmware in an emulator, talking to an SX1276. Not measured on the air |
| The same FSK on chips of other makers | Next. The [radio slot](compatible-board.md#the-radio-slot) of the Classic and Edu boards is for this |
| Waveform of our own, with error correction | Research. Help wanted |

There is no ARIS radio chip, and we will say so until there is one.

## Profiles

A network uses one profile: a node with LoRa and another with FSK do not hear each other. Today both radios of a module use the same profile, so no courier can join them either.

| | LoRa SF7, 125 kHz | FSK50 |
|---|---|---|
| Time on air of 60 bytes | 113 ms | 11.5 ms |
| Messages in a band with 1 % duty cycle | × 1 | × 9 |
| Signal needed | 7.5 dB *below* the noise | 8 dB *above* the noise |
| Range in the model of our simulator | × 1 | between 1/2 and 1/6 |
| Modulation | Property of Semtech, inside its chips | Open. Dozens of chips do it |

```bash
arisr config --radio fsk50      # back with: --radio lora
```

Choose FSK for many nodes near each other, or many messages. Choose LoRa to go far. Try both in the
[live simulator](https://aris-radio.github.io/arisr-live/), in *Radio*.

FSK50 is refused in US915 and AU915: their rules ask for 500 kHz of bandwidth or frequency hopping.

### FSK50, exactly

| | |
|---|---|
| Modulation | 2-GFSK, BT = 0.5 |
| Bit rate | 50 kbit/s |
| Deviation | 25 kHz (410 × 61.035 Hz) |
| Preamble | 5 bytes `0xAA` |
| Sync word | `A5 2D D4 C3` |
| Length | 1 byte: bytes of the chunk |
| Content | The ARIS chunk, whitened (PN9 of the SX1276, `DcFree` = 10; on an SX1262, seed `0x1FF`) |
| CRC | 2 bytes, CCITT, as the SX1276 with `CrcOn` = 1 and `CrcWhiteningType` = 0 (on an SX1262, type `0x06`) |
| Order | Most significant bit first |

The channel, the power and the duty cycle are those of the [region](../build/regions.md).

## Write the driver of another radio

The network layer asks for very little. Two things describe the radio:

```c
static uint32_t my_airtime(uint16_t len) { return (len + 12u) * 160u; }      /* microseconds, never 0 */
const arisr_phy_t my_radio = { "MINE", my_airtime, 8 * 4 };                  /* minimum SNR, in quarters of a dB */

cfg.phy = &my_radio;        /* NULL = LoRa */
```

and four connect it:

| What | When |
|---|---|
| `ops.radio_send` | Send these bytes. Return at once |
| `ops.channel_busy` | Is somebody transmitting now? |
| `arisr_node_tx_done()` | Call it when the transmission ends |
| `arisr_node_rx()` | Call it with each chunk received, its RSSI and its SNR |

A radio is good for ARIS if it:

1. carries chunks of up to 255 bytes, whole or not at all;
2. listens while it is not transmitting;
3. can tell whether the channel is busy;
4. measures the signal of each chunk, because routes are chosen with it. If it only gives RSSI, take away the noise of its bandwidth.

In the firmware, a driver is five functions: `radio_driver_t`, in
[`arisr_radio.h`](https://github.com/aris-radio/firmware-core/blob/main/include/arisr_radio.h). At the start the firmware asks each driver whether its chip is there.
[`sx127x.c`](https://github.com/aris-radio/firmware-core/blob/main/source/sx127x.c) and
[`sx126x.c`](https://github.com/aris-radio/firmware-core/blob/main/source/sx126x.c) are two examples, one of registers and one of commands. Their test,
[`test_core.c`](https://github.com/aris-radio/firmware-core/blob/main/test/test_core.c), has a model of each chip, and they hear each other: write one
for yours before you solder anything.

## Why not a LoRa of our own

Because it is patented, and because the value of ARIS is not there. A waveform of our own should win on something else: being free for any chip.
