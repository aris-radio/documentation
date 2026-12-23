# When it does not work

It happens to everybody. Connect the nodes to the computer, all that you have, and let the tool look first:

```bash
arisr doctor
```

It asks each node how it is, compares them, and says what is wrong and what to do. It does not transmit and it changes nothing. For example, with two nodes that have different keys:

```text
  ok    radio found: KR920, 922.100 MHz, SF7
  note  it hears chunks and accepts none
        -> the key is different: write it again in all the nodes
```

If it does not know `doctor`, update the tool: `git -C lib-arisr-c pull` and `pip install ./lib-arisr-c/python`.

For everything else, start at the top and stop at the first line that fits.

## The computer and the node

| What you see | Try |
|---|---|
| `arisr` is not recognised | Activate the environment: `source aris/bin/activate`, or `aris\Scripts\Activate.ps1` on Windows |
| Windows refuses to run `Activate.ps1` | Open the *Command Prompt* instead of PowerShell and use `aris\Scripts\activate.bat` |
| `--port or ARISR_PORT is needed` | Say which port: `arisr --port COM3 info`. The port goes **before** the order |
| `could not open port`, `No such file or directory` | That is not its name. Look for it [again](install.md#3-the-name-of-the-port) |
| No new port appears when you connect it | Another USB cable: many only charge. On Windows, the driver of the adapter may be missing |
| `Permission denied` on Linux | The [`dialout` group](install.md#3-the-name-of-the-port), and log in again |
| `the module does not answer` | Is another program using the port? Then: RX and TX swapped, GND not joined, adapter at 5 V |

## The node and its radio

| What you see | Try |
|---|---|
| The light does not flash | Power. Then load the firmware again |
| Two flashes a second | It has no network: `arisr config --net-a …` |
| Five flashes a second, `state no radio` | NSS, SCK, MISO, MOSI, RESET and the supply of the radio, in that order. A radio with an SX1262 also needs its BUSY wire, and firmware 2.3 or newer |

## Two nodes that do not see each other

Run `arisr info` in both and compare. **Network, key, region and SF must be equal.** The key is not shown, so if in doubt, write it again in
both.

| What you see | Try |
|---|---|
| `peers` is empty in both | Wait two minutes. Then the antennas, DIO0, and a module of another band |
| Both have the light right, and nothing | Run `arisr stats` twice, one minute apart, and look at what grows |
| `foreign` grows | It hears another network. The name (`--net-a`) is different |
| `dropped` grows, and `rx` does not | It hears yours, and does not understand it. The key is different |
| Only `tx` grows | It hears nothing. Antenna, SF, region, DIO0 |
| They see each other far apart, and not on the table | Too close, or too much power. Separate them, and `--power 2` |

## It works, but badly

| What you see | Try |
|---|---|
| Some messages are lost | Send them with `--to`: the node repeats them until they are confirmed |
| `no result within 60 s` | The node is still trying. It may take over two minutes to give up on a far one. Wait before sending more |
| `not delivered` | Is the other one in `arisr peers`? Does it have a route? |
| Everything goes slowly after sending a lot | You have used up your [time on the air](../build/regions.md). The node waits, and goes on by itself |
| `not possible in this role or state` | It has no network yet, or it is a relay or a repeater, which do not send messages of their own |

## Start again from zero

There is no harm in configuring a node again as many times as you want. It keeps its address and everything that you do not mention.

If nothing helps, [open an issue](https://github.com/aris-radio/documentation/issues). Say which board and radio, and paste the output of `arisr info` and `arisr
stats` of both nodes. **Never paste the key.**
