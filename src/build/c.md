# C

The C driver is two files, `include/arisr.h` and `source/arisr.c`, in [lib-arisr-c](https://github.com/aris-radio/lib-arisr-c). C99, no dynamic memory, no threads, and
2.2 KB of RAM. A third file, `source/arisr_serial.c`, adds the serial ports of Linux, macOS, BSD and Windows.

## Try it

```bash
git clone https://github.com/aris-radio/lib-arisr-c.git
cd lib-arisr-c
make
./bin/listen /dev/ttyUSB0
```

<div class="see">

```text
firmware 2.3.0, state 0, 868.300 MHz SF7
b2:ab:fe:75:4f:e8: reading 1
```

State 0 is *running*. The second line appears when a message arrives.

</div>

`make test` runs the tests of both drivers without any hardware.

## A complete program

It sends a reading every minute, and says whether it arrived.

```c
{{#include ../../listings/sensor.c}}
```

```bash
cc -Iinclude sensor.c source/arisr.c source/arisr_serial.c -o sensor
./sensor /dev/ttyUSB0 46:c7:cc:09:33:2e
```

<div class="see">

```text
message 1: delivered
```

</div>

## How it works

There is one structure, `arisr_t`, and nothing hidden. **Nothing happens unless you call `arisr_poll`.** It reads what the module says, and calls your functions from inside. There are no threads, so
your callbacks need no locks.

```c
int arisr_poll(arisr_t *a, uint32_t ms);
```

It attends to the module for `ms` milliseconds and returns 0, or a negative number if the port broke. Call it with a small number inside your main loop, or with a big one if you have nothing else to do.

| Function | For |
|---|---|
| `arisr_open_serial(a, port, baud)` | Open a serial port. `arisr_close_serial` closes it |
| `arisr_open(a, io, ctx)` | Use any other way of moving bytes |
| `arisr_on_message`, `arisr_on_result`, `arisr_on_key` | Say which functions to call |
| `arisr_get_info(a, info)` | Who the module is, and its state |
| `arisr_send(a, net, mac, data, len, flags)` | Send. `mac` NULL for everybody |
| `arisr_send_multi(a, net, macs, n, data, len, flags)` | Send to several |
| `arisr_send_courier(a, net, dst_net, mac, data, len)` | Send to another network |
| `arisr_get_peers(a, out, max)` | The nodes that it knows |
| `arisr_set`, `arisr_set_network`, `arisr_save` | Configure |
| `arisr_set_key`, `arisr_use_key` | Change the key by radio |

The flags are `ARISR_RELIABLE` and `ARISR_URGENT`, with the [same meaning](python.md#sending) as in Python.

> [!WARNING]
> The `data` of a received message is only valid **during** the callback. Copy it if you need it afterwards.

## Errors

The functions return 0 or a positive number if all went well. If not:

| Result | Meaning |
|---|---|
| From -1 to -99 | The module refused. Change the sign and look in [the list of errors](host-interface.md#errors) |
| `ARISR_E_IO` (-100) | The port failed |
| `ARISR_E_TIMEOUT` (-101) | The module did not answer in `timeout_ms`, 2000 by default |
| `ARISR_E_SIZE` (-102) | Something does not fit |
| `ARISR_E_REPLY` (-103) | An answer that makes no sense |

## Configuring from C

```c
uint8_t sf = 9;
arisr_set(&radio, ARISR_CFG_SF, &sf, 1);
arisr_set_network(&radio, 0, (const uint8_t *)"ARIS", key, (uint32_t)time(NULL));
arisr_save(&radio);              /* the module restarts now */
```

The last argument of `arisr_set_network` is the time, in seconds since 1970. It protects the key if the memory of the module is ever wiped:
[why](keys.md#the-counter-and-the-clock). Without a clock, pass 0, and never put an old key again in a module that has been erased.

Numbers of more than one byte in `arisr_set` go in big endian: the most significant byte first.

## Another way of moving bytes

Fill in an `arisr_io_t` with up to four functions:

```c
typedef struct {
    int      (*read)(void *ctx, uint8_t *buf, size_t max);          /* bytes read, 0 = none now, < 0 = broken */
    int      (*write)(void *ctx, const uint8_t *buf, size_t len);   /* writes everything, < 0 = broken */
    uint32_t (*millis)(void *ctx);
    void     (*idle)(void *ctx);                                    /* optional: called while waiting */
} arisr_io_t;
```

`read` must not wait. If there is nothing, it returns 0. Put in `idle` whatever must go on while the driver waits for an answer: a watchdog, a screen.
The [next page](arduino.md) does it with the SPI bus.

On a small microcontroller, compile with `-DARISR_HOST_MAX=256`. It is the biggest frame accepted, and it takes most of the RAM of `arisr_t`. A
longer message will not be received.
