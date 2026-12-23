"""Obeys "open" from a short list of nodes and answers. Usage: python gate.py PORT ALLOWED_ADDRESS..."""
import sys

from arisr import Module


def open_gate():
    print("the gate opens", flush=True)             # put your relay here


port, allowed = sys.argv[1], {a.lower() for a in sys.argv[2:]}
with Module(port) as m:
    for msg in m.messages():
        if msg.data != b"open":
            continue
        if not msg.authenticated or msg.origin not in allowed:
            print("refused:", msg.origin, flush=True)
            continue
        open_gate()
        m.send("opened", to=msg.origin, reliable=True)
