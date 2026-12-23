"""Says when the mailbox has been opened. Usage: python mailbox.py PORT"""
import sys
import time

from arisr import Module

with Module(sys.argv[1]) as m:
    print("waiting for the mailbox")
    for msg in m.messages():
        if msg.data == b"ARISR button" and msg.authenticated:
            print(time.strftime("%H:%M"), "somebody opened the mailbox", msg.origin, flush=True)
