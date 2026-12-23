"""Writes the temperatures that arrive to a file. Usage: python greenhouse_logger.py PORT FILE.csv"""
import csv
import sys
import time

from arisr import Module

port, name = sys.argv[1:3]
last = {}
with Module(port) as m, open(name, "a", newline="") as f:
    table = csv.writer(f)
    for msg in m.messages():
        if not msg.authenticated:
            continue                                # anybody can write to a public network
        try:
            n, degrees = msg.data.decode().split(";")
            n, degrees = int(n), float(degrees)
        except ValueError:
            continue                                # some other message
        lost = max(0, n - last.get(msg.origin, n - 1) - 1)
        last[msg.origin] = n
        table.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), msg.origin, degrees, lost])
        f.flush()
        print(msg.origin, degrees, "after %d lost" % lost if lost else "ok", flush=True)
