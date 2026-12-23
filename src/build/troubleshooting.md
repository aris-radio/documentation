# Troubleshooting

For beginners there is [a simpler page](../start/not-working.md). This one goes by symptoms and counters.

## Read this first

```bash
arisr --port /dev/ttyUSB0 info
arisr --port /dev/ttyUSB0 stats
arisr --port /dev/ttyUSB0 peers
```

The counters start at zero on each restart. Look at them **twice, one minute apart**: what matters is what grows.

## By counters

| What grows | It means | Look at |
|---|---|---|
| Only `tx` | It speaks and hears nothing | Antenna, SF, frequency, DIO0 |
| Nothing, not even `tx` | It does not transmit | State, duty cycle used up, a channel that is always busy |
| `foreign` | Chunks of another network, or noise that looks like one | Nothing, if the neighbours have a network. If it is yours: the identifier is different |
| `dropped`, and not `rx` | Chunks with your identifier that cannot be used | **The key is different.** Or a network with the same identifier next door |
| `dropped` and `auth_fail` | They pass the signature and not the seal | Somebody alters chunks. Or a different key that coincides by chance in the signature: 1 in 256 |
| `replay` | Old copies | An attacker, or a node that was erased and has the wrong clock |
| `retries` | Weak links or a full channel | `snr` in `peers`, and the traffic of the whole network |
| `failed` | Messages given up | The route to that destination |

> [!NOTE]
> With a wrong key the counter that grows is `dropped`, and not `auth_fail`, although the name suggests otherwise. The signature at the beginning of each chunk also comes from the key, and it is checked before.

## By symptom

| Symptom | Cause and way out |
|---|---|
| `radios 0` in `info` | Without a network it is normal: the radio is not started. With a network, the state is `no radio` and the fault is in the SPI wires or in the chip |
| `the module does not answer` after `config` | It is restarting. Wait for a couple of seconds |
| `the module refused: invalid argument` | A value out of range, or `config` without any setting |
| `the module refused: no resources` | More messages at once than it can take: 2 with STM32F103, 4 with STM32F411. Wait for a result |
| `role courier` is refused | `--net-b` is missing |
| `no result within 60 s` | It is still trying. Several jumps, a node that is off, or the duty cycle |
| A node is seen by one, and does not see it back | More power or a better antenna on one side. Links must work both ways |
| Two nodes appear and disappear | A link at the edge. Its cost goes up and down. Add a node or raise it |
| `peers` shows a node, with route `-` | It was heard, and there is no way to it now. It may also be behind a [repeater](roles.md#repeater) |
| Messages arrive seconds later than usual | The duty cycle. Compare `airtime_ms` with the time since the start: the limit is 1 % in `EU868` |
| After a power cut, the first message to a node takes longer | [The freshness question](../inside/network.md#freshness), if that node was behind the others. It happens once |
| It works on the table, and not in its place | The box is metal, the antenna is next to metal, or a U.FL connector has come off |
| It does not work on the table, and it does in its place | Too close. `--power 2` and three metres |

## By light

The status light is explained in [What the lights mean](../start/lights.md). If TX flashes and RX of the node next to it does not, the problem is in the air. If neither flashes, it is before the air.

## Recovering a module

* **Configure it again.** It solves almost everything, and does not change its address.
* **Load the firmware again.** It does not erase the configuration.
* **Erase the whole memory**, only as a last resort. Read before [what it means for the key](keys.md#the-counter-and-the-clock).

## Asking for help

Open an issue in the repository that corresponds, or in [documentation](https://github.com/aris-radio/documentation/issues) if you do not know which. Put:

1. what you expected, and what happens,
2. board, radio, antenna and distance,
3. `info`, `stats` and `peers` of **both** ends,
4. some lines of `arisr monitor`.

`monitor` shows addresses and sizes, and the content stays encrypted. Without the key, nobody will read it. **Never publish the key.**
