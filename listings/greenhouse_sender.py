"""Sends a temperature every few minutes. Usage: python greenhouse_sender.py PORT ADDRESS [SECONDS]"""
import sys
import time

from arisr import ArisrError, Module


def temperature():
    """In degrees. This one is the processor of a Raspberry Pi: put your sensor here."""
    with open("/sys/class/thermal/thermal_zone0/temp") as f:
        return int(f.read()) / 1000


port, address = sys.argv[1:3]
pause = float(sys.argv[3]) if len(sys.argv) > 3 else 300
with Module(port) as m:
    n = 0
    while True:
        n += 1
        text = "%d;%.1f" % (n, temperature())
        try:
            ok = m.wait(m.send(text, to=address, reliable=True))
            print(text, "delivered" if ok else "lost", flush=True)
        except ArisrError as e:
            print(text, "not sent:", e, flush=True)
        time.sleep(pause)
