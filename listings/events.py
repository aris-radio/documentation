"""One loop for messages and delivery results. Usage: python events.py PORT ADDRESS"""
import sys

from arisr import Message, Module, Result

port, address = sys.argv[1:3]
with Module(port) as m:
    waiting = {m.send("reading %d" % n, to=address, reliable=True): n for n in (1, 2)}
    for e in m.events(timeout=30):
        if isinstance(e, Message):
            print("from", e.origin, e.data)
        elif isinstance(e, Result) and e.handle in waiting:
            print("reading", waiting.pop(e.handle), "delivered" if e.ok else "lost", flush=True)
            if not waiting:
                break
