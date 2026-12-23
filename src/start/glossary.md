# Words explained

In plain words, and in the sense that they have in this book.

**Acknowledgement.** The "I have it" that a node answers when it receives a message sent to it. Also ACK.

**Address, MAC.** The name of a node: six pairs of characters, such as `46:c7:cc:09:33:2e`. No two are the same.

**Airtime, time on air.** How long a transmission lasts. The scarcest thing in a radio network, because everybody shares it.

**Antenna.** What turns electricity into waves, and back. Always connected before the power.

**Authenticated.** With a good seal: it was made by somebody who has the key, and nothing was changed on the way.

**Band.** A range of frequencies. ARIS uses those around 868 and 915 MHz, and has a region for 433.

**Broadcast.** To speak to everybody at once, without asking for an answer.

**Channel.** The exact frequency on which a network speaks. All its nodes share one.

**Chunk.** What the specification calls each packet that goes through the air. A long message travels in several.

**Counter.** The number that grows with each message and exposes old copies.

**Courier.** A node that belongs to two networks and carries messages from one to the other, even by travelling.

**dBm.** Unit of radio power. 14 dBm is 25 thousandths of a watt. Each 3 more is twice the power.

**Duty cycle.** The part of the time that a device may transmit. In Europe, on the channel of ARIS, 1 %.

**Firmware.** The program inside a board.

**HELLO.** The announcement by which nodes find each other, about once a minute.

**Hop.** Each jump of a message from one node to the next.

**Host.** The computer or microcontroller that gives orders to a module.

**Key.** The secret of the network: 32 hexadecimal characters. Without it nothing can be read or sent.

**LoRa.** The way of modulating the radio that ARIS uses to go far: slow, and very good at hearing weak signals.

**Module.** The board that has the radio and runs the firmware, seen from your project.

**Network identifier.** The name of the network, of four characters, such as `ARIS`.

**Node.** Each device of the network. Also the most common of the four roles.

**Port.** The name that the computer gives to a connected device: `/dev/ttyUSB0`, `COM3`.

**Region.** The set of rules of a place: frequency, power and duty cycle.

**Relay.** A node that only passes on messages of others and knows the ways.

**Repeater.** A simpler relay: it repeats what it hears from its network, once, without knowing the ways.

**Route.** The next node to whom a message is handed so that it gets to its destination.

**RSSI.** Strength of the received signal, in dBm. −60 is strong, −120 is very weak.

**SF, spreading factor.** From 7 to 12, how slowly the radio speaks. Higher is farther and slower. Equal in the whole network.

**SNR.** How far the signal is over the noise, in decibels. LoRa works even when it is negative.

**SX1276, SX1262.** The radio chips that ARIS supports. The second is newer. They understand each other.

**Terminal.** The window where you write orders to the computer.
