# Choosing a board

The ARIS family has four boards. All of them run the same firmware and speak the same language, so you can mix them. They differ in
size and in what they have around the radio.

| | |
|---|---|
| ![ARIS Edu](../images/board-edu.jpg) | ![ARIS Classic](../images/board-classic.jpg) |
| ![ARIS Mini](../images/board-mini.jpg) | ![ARIS Nano](../images/board-nano.jpg) |

| Board | Choose it if | What sets it apart |
|---|---|---|
| **Edu** | You are starting, or you teach | Big buttons and lights marked with icons, a sensor of temperature and humidity, a place for a small screen |
| **Classic** | You experiment, or you want a node next to a computer | Every pin on a connector, and a slot for a second radio |
| **Mini** | You want to leave a node outside | Connector and charger for a battery |
| **Nano** | You design your own product | As small as reasonable. It is soldered onto another board |

> [!IMPORTANT]
> The four are **designed, not built, and not on sale**. The pictures are drawn by the computer. This table helps you to choose when they exist. If you want something in
> your hands today, go to [Building your first two nodes](first-boards.md).

## Three questions that decide

**Is it your first time?** Edu. You can see it work without connecting anything else.

**Will it live outside?** Mini, inside a box that keeps the rain out. Be aware that today the radio listens all the time, so it
uses power all the time. There is no sleep mode yet, and nobody has measured how long a battery lasts.

**Is it going to stay next to a computer?** Classic.

## 868 or 915? The number that must match

Each part of the world has its own radio bands. The radio and the antenna are bought for one of them:

| Where | Buy | Region in the settings |
|---|---|---|
| Europe | 868 MHz | `EU868` |
| United States, Canada | 915 MHz | `US915` |
| Australia | 915 MHz | `AU915` |
| Parts of Asia | 915 MHz | `AS923` |
| India | 868 MHz | `IN865` |
| South Korea | 915 MHz | `KR920` |

All the nodes of a network must be of the same band. If your country is not here, look up its rules before buying. More detail in
[Regions and duty cycle](../build/regions.md).

The complete designs are in [`hardware`](https://github.com/aris-radio/hardware).

Next: [following without hardware](simulator.md), or straight to [the antenna](antenna.md) if you have the parts.
