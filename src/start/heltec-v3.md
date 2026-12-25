# With a board you can buy: Heltec V3

The WiFi LoRa 32 V3 of Heltec has a processor (ESP32-S3), a radio (SX1262) and a USB connector on the same board. There is nothing to solder, and one cable is enough: it is the shortest way to a node.
See [how far it has been checked](../status.md) before you buy.

## What to buy, for each node

| Part | Look at |
|---|---|
| Heltec WiFi LoRa 32 **V3** | The version for **868 or 915 MHz**. That of 433 to 510 MHz does not serve, nor do the V2 and the V4, which are other boards |
| Antenna | Of [your band](boards.md#868-or-915-the-number-that-must-match). It usually comes in the box |
| USB-C cable | One that carries data. Many of those for charging do not |

## Load ARIS

1. **Connect the antenna.** [Always first](antenna.md).
2. Download the file ending in `-full.bin` from the [versions](https://github.com/aris-radio/firmware-esp32/releases).
3. Follow [Installing the tool](install.md) up to the name of the port. In that same window, install the program that loads the board:

```bash
pip install esptool
```

4. Go to the folder of the download and load it. Change the port and the name of the file to yours:

```bash
python3 -m esptool --chip esp32s3 --port /dev/ttyUSB0 write_flash 0x0 arisr-heltec-v3-v2.4.2-full.bin
```

<div class="see">

`Hash of data verified.` near the end. The node starts by itself.

</div>

If it says that it cannot connect, hold the `PRG` button, press and release `RST`, let go of `PRG`, and repeat the line.

## Talk to it

On the same cable:

```bash
arisr --port /dev/ttyUSB0 info
```

The answer begins with `board 6`. Go on with [Your first message](first-message.md): from here everything is the same.

## The light, the button and the screen

The white light says the [state](lights.md). There is none for sending or receiving. The `PRG` button sends a test message to everybody. The screen, the WiFi and the Bluetooth are off.

## Change to another version

The file ending in `-full.bin` erases the configuration. To keep it, use the one ending in `-update.bin`, with `0x10000` in place of `0x0`.
