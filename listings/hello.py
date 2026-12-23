"""Sends one message and waits for the answer of the radio. Usage: python hello.py PORT ADDRESS"""
import sys

from arisr import ArisrError, Module

port, address = sys.argv[1:3]
try:
    with Module(port) as m:
        info = m.info()
        print("I am", info.mac, "and I am", info.state)
        handle = m.send("hello from Python", to=address, reliable=True)
        print("delivered" if m.wait(handle) else "lost")
except ArisrError as e:
    sys.exit("the module says: %s" % e)
