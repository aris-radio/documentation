"""One alarm for several nodes: all of them must confirm. Usage: python alarm.py PORT ADDRESS..."""
import sys

from arisr import Module

with Module(sys.argv[1]) as m:
    handle = m.send("water in the cellar", to=sys.argv[2:], urgent=True)
    print("all have it" if m.wait(handle) else "at least one did not confirm")
