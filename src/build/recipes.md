# Recipes

Complete programs, to copy and change. All of them have run with two modules in the [emulator](../inside/simulator.md#two-real-binaries-in-the-emulator). They are in the folder
[`listings`](https://github.com/aris-radio/documentation/tree/main/listings).

## Temperatures to a file

One node measures, and another, in the house, writes. It is the start of almost any project.

The one that measures, on a Raspberry Pi next to its module:

```python
{{#include ../../listings/greenhouse_sender.py}}
```

The one that writes:

```python
{{#include ../../listings/greenhouse_logger.py}}
```

```bash
python3 greenhouse_logger.py /dev/ttyUSB0 greenhouse.csv
python3 greenhouse_sender.py /dev/ttyUSB0 b2:ab:fe:75:4f:e8
```

The first line, in the house. The second, in the greenhouse, with the address of the node of the house.

<div class="see">

On one side `1;41.2 delivered`, and on the other `46:c7:cc:09:33:2e 41.2 ok`. The file opens in any spreadsheet.

</div>

Three ideas worth copying:

* **Number the readings.** That is how the one that receives knows that something is missing, without asking.
* **Do not stop at an error.** `ArisrError` is caught, and the next reading is tried in its turn.
* **Distrust what arrives.** Whatever does not look like a reading is ignored instead of breaking the program.

If you have many sensors, add some seconds at random to the pause, so that they do not all speak at the same time.

## A gate that only obeys some

```python
{{#include ../../listings/gate.py}}
```

```bash
python3 gate.py /dev/ttyUSB0 b2:ab:fe:75:4f:e8
```

<div class="see">

`the gate opens` when the order comes from the list, and `refused:` with the address when it does not. In both cases the one that sent it reads `delivered`: the module received the message. The
real confirmation is the `opened` that comes back.

</div>

> [!CAUTION]
> The list of addresses avoids mistakes, not attacks. Everybody in a network shares the key, so any node can pretend to be another. If the gate matters, give it a network of its own, with only those who may
> open it. And a radio order must never be the only thing that stops a machine that can hurt someone.

To read the `opened`, the one that sends the order must keep the port open: send and listen in the same program, as in [`events()`](python.md#everything-in-one-loop). With two separate `arisr` commands the answer is
lost between one and the other.

## An alarm that everybody must confirm

```python
{{#include ../../listings/alarm.py}}
```

```bash
python3 alarm.py /dev/ttyUSB0 46:c7:cc:09:33:2e 7a:10:3c:55:e2:91
```

<div class="see">

`all have it`, or `at least one did not confirm`. In the second case it does not say which. If you need to know, send one message to each.

</div>

Up to nine addresses. Each one answers in its turn, so that with many the answer takes longer.

## A button without a computer

A push button between PA0 and GND sends `ARISR button` to everybody. Without a host and without a program: [the mailbox](../start/mailbox.md) uses it. It is also the quickest way to ask in the field "who hears
me?", with somebody next to `arisr listen` at the other end.

## Always on

On a Raspberry Pi, let the system start the program and raise it if it falls. In `/etc/systemd/system/greenhouse.service`:

```ini
[Unit]
Description=Temperatures of the greenhouse

[Service]
ExecStart=/home/pi/aris/bin/python /home/pi/greenhouse_logger.py /dev/ttyUSB0 /home/pi/greenhouse.csv
User=pi
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable --now greenhouse
```

With two USB adapters, `ttyUSB0` and `ttyUSB1` may swap on each start. The names in `/dev/serial/by-id/` do not.

## Ideas for the next one

| Project | Kind of message | Watch out for |
|---|---|---|
| Level of a tank | Broadcast every 15 minutes | Send also when it changes a lot |
| Doors and windows | Reliable, when they change | And one a day, to know that the sensor is alive |
| Irrigation | Reliable, with an answer from your program | That it closes by itself if nobody says anything |
| Weather station | Broadcast | Several readings in one message |
| News between two huts | [Courier](roles.md#courier) | It may take a day |
