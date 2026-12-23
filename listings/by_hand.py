"""Asks a module who it is without the driver: only the bytes. Usage: python by_hand.py PORT"""
import struct
import sys

import serial                                       # pip install pyserial


def crc16(data):
    crc = 0xFFFF
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = (crc << 1 ^ 0x1021 if crc & 0x8000 else crc << 1) & 0xFFFF
    return crc


body = struct.pack(">HB", 1, 0x01)                  # length of type + payload, type AHI_INFO, no payload
request = b"\xa5" + body + struct.pack(">H", crc16(body))
print("->", request.hex(" "))

s = serial.serial_for_url(sys.argv[1], 115200, timeout=2)
s.write(request)
while True:
    first = s.read(1)
    if not first:
        sys.exit("no answer")
    if first != b"\xa5":                            # not the start of a frame
        continue
    head = s.read(3)
    length, kind = struct.unpack(">HB", head)
    payload, crc = s.read(length - 1), s.read(2)
    if struct.pack(">H", crc16(head + payload)) != crc:
        continue
    print("<-", (b"\xa5" + head + payload + crc).hex(" "))
    if kind == 0x81:                                # the answer. Anything else is a report that was on its way
        print("MAC", payload[4:10].hex(":"), "firmware", payload[23:].decode())
        break
