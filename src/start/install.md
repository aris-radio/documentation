# Installing the tool

`arisr` is a small program that talks to a node connected to your computer. You use it from the **terminal**: a window where you write an
order, press Enter and read the answer.

| System | How to open the terminal |
|---|---|
| Windows | Start menu, write `PowerShell` |
| macOS | Press ⌘ and the space bar, write `Terminal` |
| Linux | Ctrl + Alt + T on most desktops |

## 1. Python

The tool is written in Python, version 3.8 or newer. Ask whether you have it:

```bash
python3 --version
```

<div class="see">

`Python 3.` and some number. If you get an error, install it from [python.org](https://www.python.org/downloads/). On Windows, tick *Add Python to PATH*
during the installation, and write `python` wherever this book says `python3`.

</div>

## 2. The tool

These lines create a folder where the tool lives, separate from the rest of your computer, and install it there. You also need
[git](https://git-scm.com/downloads), which downloads the code.

On macOS and Linux:

```bash
git clone https://github.com/aris-radio/lib-arisr-c.git
python3 -m venv aris
source aris/bin/activate
pip install ./lib-arisr-c/python
```

On Windows, the third line changes:

```powershell
git clone https://github.com/aris-radio/lib-arisr-c.git
python -m venv aris
aris\Scripts\Activate.ps1
pip install .\lib-arisr-c\python
```

The line with `activate` puts the tool within reach **of this window**. Each time that you open a new terminal, go to the same folder and
write it again.

Now check:

```bash
arisr --help
```

<div class="see">

```text
usage: arisr [-h] [-p PORT]
             {doctor,info,peers,stats,listen,monitor,keygen,send,measure,bridge,range,rekey,config} ...

Talk to an ARISR radio module
```

and the list of orders. If the terminal says that it does not know `arisr`, the `activate` line is missing.

</div>

## 3. The name of the port

The computer gives a name to each thing connected by USB. Find the one of your node:

| System | Looks like | How to find it |
|---|---|---|
| Linux | `/dev/ttyUSB0` | `ls /dev/ttyUSB*` |
| macOS | `/dev/cu.usbserial-1410` | `ls /dev/cu.usb*` |
| Windows | `COM3` | *Device Manager*, *Ports (COM & LPT)* |

The easy way, on any system: look at the list, connect the node, look again. The new one is yours.

On Linux, the first time you will probably read `Permission denied`. Your user must belong to a group called `dialout` (`uucp` on Arch):

```bash
sudo usermod -a -G dialout $USER
```

Log out and in again for it to take effect.

## 4. Say hello to the node

```bash
arisr --port /dev/ttyUSB0 info
```

Change `/dev/ttyUSB0` to your port, here and in the rest of the book.

<div class="see">

```text
board     1
state     unprovisioned
protocol  3
role      node
mac       b2:ab:fe:75:4f:e8
region    EU868
sf        7
freq_hz   868300000
bw_hz     125000
radios    0
max_msg   1024
version   2.4.1
```

`unprovisioned` means that it has no network yet. `radios 0` is also normal at this point: the node does not look for its radio until it has a
network. `mac` is its address. Write it on a sticker, on the board.

</div>

<div class="try">

If you always use the same node, save typing. On macOS and Linux:

```bash
export ARISR_PORT=/dev/ttyUSB0
arisr info
```

On Windows: `$env:ARISR_PORT = "COM3"`. It lasts until you close the window.

</div>

Next: [your first message](first-message.md).
