#!/usr/bin/env python3
"""Does this device speak ARIS? Examines an implementation of version 3 against the specification, rule by rule.

    conformance.py [--speed N] [--only WORD] [--report FILE] -- ADAPTER [ARGUMENTS]

ADAPTER is a program that joins this one to the device: the page "The conformance examination" of the book says how to write one. Only Python 3.8 is needed.
The device must be in the network a1150001 with the key of the test vectors, and without duty cycle limit (region IN865, for example)."""
import argparse
import json
import os
import queue
import random
import subprocess
import sys
import threading
import time

from wire import (ACK, BROADCAST, DATA, FRESH, HELLO, TYPED, Bad, Chunk, Net, decode, encode, fix_crc)

ROLES = ["node", "relay", "repeater", "courier"]


def station(n): return bytes([2, 0x41, 0x52, 0x49, 0xF0, n])


A, B, C, NOBODY = station(1), station(2), station(3), station(99)           # the examiner is several nodes at once


class Fail(Exception): pass


class Skip(Exception): pass


class Device:
    """The device at the other end of the adapter, and all that it has ever transmitted"""
    def __init__(self, command, net, speed):
        self.net, self.speed, self.lines = net, speed, queue.Queue()
        self.can, self.got, self.heard, self.broken = set(), [], [], {}
        self.sealed, self.top, self.ctr, self.id = {}, 0, 0, 0
        self.mac = self.hello = None
        self.answers, self.pending, self.good = True, [], set()
        self.p = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        for line in self.p.stdout: self.lines.put(line.split())
        self.lines.put(None)

    def tell(self, *words):
        try: self.p.stdin.write(" ".join(words) + "\n")
        except OSError: raise Fail("the adapter has ended")

    def put(self, c): self.tell("air", (c if isinstance(c, bytes) else encode(self.net, c)).hex())

    def new(self, dest=None, origin=A, **kw):
        """A chunk with a fresh counter, above all that has been heard"""
        self.ctr, self.id = max(self.ctr, self.top) + 1, (self.id + 1) % 128
        return Chunk(origin, dest or self.mac, **{"ctr": self.ctr, "id": self.id, **kw})

    def hear(self, seconds, want=lambda c: True):
        """The first chunk of the device that passes `want`, or None. It looks at all of them, and answers the questions of freshness"""
        end = time.monotonic() + seconds / self.speed
        while True:
            try: w = self.lines.get(timeout=max(end - time.monotonic(), 0.0001))
            except queue.Empty: return None
            if w is None: raise Fail("the adapter has ended")
            if not w: continue
            if w[0] == "can": self.can |= set(w[1:])
            elif w[0] == "got": self.got.append((bytes.fromhex(w[1].replace(":", "")), bytes.fromhex(w[2] if len(w) > 2 else "")))
            elif w[0] == "air":
                raw = bytes.fromhex(w[1])
                c = self.examine(raw)
                if c is None: continue
                if self.answers and c.opt == FRESH and c.ret and c.dest == A:
                    self.put(self.answer(c, self.pending))
                if want(c): return c

    def answer(self, q, counters, wrong=0):
        self.ctr += 1                                                       # not above what was heard: a message of ours is waiting
        a = Chunk(q.dest, self.mac, FRESH, ctr=self.ctr, id=q.id, att=q.att)
        a.payload = (q.ctr + wrong).to_bytes(4, "big") + b"".join(x.to_bytes(4, "big") for x in counters)
        return a

    def examine(self, raw):
        """What has to be true of every chunk, whatever the test under way"""
        try: c = decode(self.net, raw)
        except Bad as e:
            self.broken.setdefault("badly formed (%s)" % e, raw.hex())
            return None
        def rule(ok, what):
            if not ok: self.broken.setdefault(what, raw.hex())
        rule(c.ttl <= 7, "TTL above 7")
        if c.relay is None:
            rule(c.neg_freq == 0, "NEG or FREQ are not 0")
            rule(c.reserved == 0, "reserved bits of CTRL2 are not 0")
            rule(c.att <= 5, "more than 6 attempts")
            rule(c.opt != 7, "OPT 7 is reserved")
            rule(self.sealed.setdefault(c.ctr, c.sealed) == c.sealed, "the same counter with two contents")
            rule(c.ctr < 0xF0000000, "a counter from F0000000 on")
            if c.opt == HELLO:
                rule(c.ttl == 1 and c.dest == BROADCAST and not c.ret, "a HELLO is for everybody, with TTL 1 and RET 0")
            self.top = max(self.top, c.ctr)
            self.mac = self.mac or c.origin
            rule(c.origin == self.mac, "a chunk without relay from another address")
        else:
            rule(c.relay == self.mac or self.mac is None, "R is not the address of the relay")
        c.raw = raw
        self.heard.append(c)
        return c

    def deliver(self, c, attempts=5, wait=4):
        """Sends as an origin does. Returns the acknowledgement, or None"""
        self.pending = [c.ctr]
        self.good.add(c.ctr)
        for att in range(attempts):
            c.att = att
            self.put(c)
            r = self.hear(wait, lambda r: r.opt == ACK and r.dest == c.origin and r.id == c.id and r.seq == c.seq and r.relay is None)
            if r:
                if r.payload != bytes([c.opt]) + c.ctr.to_bytes(4, "big"):
                    raise Fail("the acknowledgement does not carry the OPT and the counter of what it acknowledges")
                if r.att > att: raise Fail("the acknowledgement carries an attempt that has not been made")
                return r
        return None

    def must_deliver(self, c, what="an acknowledged message gets no acknowledgement"):
        r = self.deliver(c)
        if not r: raise Fail(what)
        return r

    def answers_to_bad(self, c):
        """An answer, but not one that comes late to a good message"""
        return c.opt == FRESH and c.ret or c.opt == ACK and int.from_bytes(c.payload[1:5], "big") not in self.good

    def silence(self, seconds, what, want=None):
        c = self.hear(seconds, want or self.answers_to_bad)
        if c: raise Fail(what if isinstance(what, str) else what(c))

    def times_got(self, data): return sum(d == data for _, d in self.got)

    def check_got(self, data, times=1):
        if "got" not in self.can: return
        self.hear(0.5, lambda c: False)
        n = self.times_got(data)
        if n != times: raise Fail("delivered %d times to its user, and not %d" % (n, times))


TESTS = []


def test(section, title, needs="", level="must"):
    def add(f):
        TESTS.append((section, title, needs.split(), level, f))
        return f
    return add


def acknowledges(c): return lambda r: r.opt == ACK and r.payload[1:5] == c.ctr.to_bytes(4, "big")


def text(n=12): return bytes(random.randrange(256) for _ in range(n))


def hello(d, origin, routes=(), ask=1, **kw):
    d.seqs = getattr(d, "seqs", {})
    d.seqs[origin] = d.seqs.get(origin, 0) + 2
    body = bytes([ask, 0, 1, d.seqs[origin]]) + bytes(8) + bytes([len(routes)]) + b"".join(m + bytes([metric, seq]) for m, metric, seq in routes)
    return d.new(BROADCAST, origin, opt=HELLO, ttl=1, payload=body, **kw)


# ---------------------------------------------------------------- discovery
@test("5", "announces itself with a HELLO, and its content is right", "hello")
def _(d):
    p = d.hello.payload
    if len(p) < 13 or len(p) != 13 + 8 * p[12]: raise Fail("the length does not match its number of routes")
    if p[12] > 21: raise Fail("more than 21 routes")
    if p[3] & 1: raise Fail("its sequence is odd")
    if p[0] > 1 or p[2] > 1: raise Fail("a field that is 0 or 1 has another value")


@test("5", "answers soon to a HELLO that asks for it, with the sequence of the last one plus 2", "hello", "should")
def _(d):
    last = [c for c in d.heard if c.opt == HELLO and c.relay is None][-1].payload[3]
    d.put(hello(d, A, ask=0))
    h = d.hear(15, lambda c: c.opt == HELLO)
    if not h: raise Fail("no HELLO in 15 s")
    if h.payload[3] != (last + 2) % 256: raise Fail("sequence %d after %d" % (h.payload[3], last))


# ---------------------------------------------------------------- reception
@test("7", "acknowledges a message and delivers it once, also when it is repeated", "user")
def _(d):
    c = d.new(ret=1, payload=text())
    d.must_deliver(c)
    c.att += 1
    d.put(c)
    if not d.hear(4, lambda r: r.opt == ACK and r.id == c.id and r.att == c.att): raise Fail("the next attempt is not acknowledged")
    d.check_got(c.payload)


@test("7", "puts together a message of three fragments", "user")
def _(d):
    parts, i = [text(40), text(40), text(17)], (d.id + 1) % 128
    for seq, part in enumerate(parts):
        d.must_deliver(d.new(ret=1, id=i, seq=seq, more=seq < 2, payload=part), "fragment %d is not acknowledged" % seq)
    d.id = i
    d.check_got(b"".join(parts))


@test("7", "does not acknowledge a fragment if it lacks the ones before", "user")
def _(d):
    for seq, more in ((1, 1), (2, 0)):
        c = d.new(ret=1, seq=seq, more=more, payload=text(40))
        d.put(c)
        d.silence(3, "it acknowledged fragment %d of a message that it does not have" % seq, acknowledges(c))


@test("7", "acknowledges as one of several destinations, with URG", "user")
def _(d):
    d.must_deliver(d.new(NOBODY, extra=[d.mac], ret=1, urg=1, payload=text()))


@test("7", "takes a message for everybody, and does not acknowledge it", "user")
def _(d):
    c = d.new(BROADCAST, payload=text())
    d.put(c)
    d.silence(2, "it acknowledged it", acknowledges(c))
    d.check_got(c.payload)


@test("2", "leaves alone a message for another node", "user")
def _(d):
    c = d.new(NOBODY, ret=1, payload=text())
    d.put(c)
    d.silence(3, "it acknowledged it", acknowledges(c))
    d.check_got(c.payload, 0)


@test("7.1", "acknowledges a typed message of a type that it does not know", "user")
def _(d):
    d.must_deliver(d.new(opt=TYPED, ret=1, payload=b"\xff\x42" + text()))


@test("2.2", "ignores the reserved bits", "user")
def _(d):
    d.must_deliver(d.new(ret=1, reserved=63, neg_freq=3, payload=text()), "it does not take a chunk that has them at 1")


@test("2.1", "does not deliver a chunk with the reserved OPT 7", "user got")
def _(d):
    c = d.new(opt=7, payload=text())
    d.put(c)
    d.hear(1, lambda c: False)
    d.check_got(c.payload, 0)
    d.must_deliver(d.new(ret=1, payload=text()), "after it, it does not take a good message")


# ---------------------------------------------------------------- what must be refused
def refused(d, bad, why):
    """bad: [(what, chunk or bytes)]. None may be answered, and afterwards the device must go on working"""
    before = len(d.got)
    for what, c in bad:
        d.put(c)
        d.silence(0.15, lambda r: "it answered to: " + what)
    d.silence(3, "it answered to one of the last: " + ", ".join(w for w, _ in bad[-8:]))
    if len(d.got) != before: raise Fail("it delivered " + why)
    d.must_deliver(d.new(ret=1, payload=text()), "after them, it does not take a good message")


def good(d): return encode(d.net, d.new(ret=1, payload=b"hello"))


@test("2.4", "refuses a chunk with any byte changed", "user")
def _(d):
    raws = [good(d) for _ in range(len(good(d)))]
    refused(d, [("byte %d" % i, r[:i] + bytes([r[i] ^ 1 << i % 8]) + r[i + 1:]) for i, r in enumerate(raws)], "a chunk with a byte changed")


@test("2.4, 4", "refuses it also with both CRC corrected: signature and tag", "user")
def _(d):
    def change(at, bit):
        r = good(d)
        return "byte %d, bit %d, with its CRC" % (at, bit), fix_crc(r[:at] + bytes([r[at] ^ 1 << bit]) + r[at + 1:])
    # ID and ARIS, CTRL without FROM and MH, O, CTRL2 without the hop fields, CTR, payload and tag, end mark
    refused(d, [change(i, i % 8) for i in range(8)] + [change(8, 4), change(10, 1), change(10, 2), change(11, 1), change(11, 5)] +
            [change(i, 1 + i % 7) for i in range(12, 18)] + [change(25, b) for b in (7, 2, 3)] + [change(26, 2)] +
            [change(i, i % 8) for i in range(30, 47)] + [change(i, i % 8) for i in range(56 - 6, 54)], "a forged chunk")


@test("2.4", "refuses a chunk cut at any length, or with lengths that are not true", "user")
def _(d):
    r = good(d)
    bad = [("cut at %d" % n, r[:n]) for n in range(1, len(r))] + [("with a byte more", r + b"\0")]
    for what, at, v in (("DEST = 255", 8, b"\x3f\xf0"), ("DEST = 9", 8, b"\x30\x90"), ("DL = 255", 24, b"\xff"), ("DL = 0", 24, b"\0"), ("DL = 1", 24, b"\x01")):
        r = good(d)
        bad.append((what, fix_crc(r[:at] + v + r[at + len(v):])))
    refused(d, bad, "a chunk cut")


@test("2.4", "goes on working after 60 packets of noise", "user")
def _(d):
    head = d.net.id + d.net.aris
    refused(d, [("noise %d" % i, (head if i % 2 else b"") + text(random.randrange(1, 247))) for i in range(60)], "noise")


@test("2", "refuses an origin that is a group address", "user")
def _(d):
    refused(d, [("group origin", d.new(origin=b"\x03" + A[1:], ret=1, payload=text()))], "it")


@test("2.4", "ignores another network, and its own network with another key", "user")
def _(d):
    c = d.new(ret=1, payload=text())
    refused(d, [("another ID", encode(Net(b"\xa1\x15\0\x02", d.net.key), c)), ("another key", encode(Net(d.net.id, bytes(16)), c))], "it")


# ---------------------------------------------------------------- counters
@test("4", "refuses a counter older than its window of 64", "user")
def _(d):
    old = d.new(ret=1, payload=text())
    d.ctr += 100
    d.must_deliver(d.new(ret=1, payload=text()))
    d.put(old)
    d.silence(3, "it answered to a counter 100 behind")
    d.check_got(old.payload, 0)


@test("4", "takes a counter that arrives late, inside the window", "user")
def _(d):
    late = d.new(ret=1, payload=text())
    d.must_deliver(d.new(ret=1, payload=text()))
    d.must_deliver(late, "it does not take the one just before the last")
    d.check_got(late.payload)


@test("4.1", "its counter goes above the highest that it has heard", "hello")
def _(d):
    d.ctr = max(d.ctr, d.top) + 5000
    jump = hello(d, A, ask=0)
    d.put(jump)
    c = d.hear(70, lambda c: c.opt == HELLO)
    if not c: raise Fail("no HELLO in 70 s")
    if c.ctr <= jump.ctr: raise Fail("it heard %d and then used %d" % (jump.ctr, c.ctr))


@test("4.1", "ignores counters from F0000000 on", "hello")
def _(d):
    d.put(hello(d, station(9), ask=0, ctr=0xF0000005))
    c = d.hear(70, lambda c: c.opt == HELLO)
    if not c: raise Fail("no HELLO in 70 s")
    if c.ctr >= 0xF0000000: raise Fail("it jumped to %d" % c.ctr)


# ---------------------------------------------------------------- forwarding
def forwarded(d, c, seconds=5):
    r = d.hear(seconds, lambda r: r.relay is not None and r.ctr == c.ctr and r.origin == c.origin)
    if r and r.but(relay=None, next=None, ttl=c.ttl, sealed=b"") != c.but(relay=None, next=None): raise Fail("it changed something else than the hop fields")
    if r and r.ttl != c.ttl - 1: raise Fail("TTL %d after %d" % (r.ttl, c.ttl))
    return r


@test("6", "repeats a flooded chunk once, with FROM, R and one TTL less", "forwards")
def _(d):
    c = d.new(NOBODY, payload=text(), neg_freq=3)
    d.put(c)
    if not forwarded(d, c): raise Fail("it did not forward it")
    d.put(c)
    d.put(c.but(relay=C, ttl=5))
    if forwarded(d, c): raise Fail("it forwarded it again")


@test("6", "forwards when it is the NEXT hop, and only then", "forwards routes")
def _(d):
    c = d.new(NOBODY, payload=text(), next=C)
    d.put(c)
    if forwarded(d, c): raise Fail("it forwarded what was for another")
    c = d.new(NOBODY, payload=text(), next=d.mac)
    d.put(c)
    if not forwarded(d, c): raise Fail("it did not forward it")


@test("6", "does not forward with TTL 1", "forwards")
def _(d):
    c = d.new(NOBODY, payload=text(), ttl=1)
    d.put(c)
    if d.hear(3, lambda r: r.relay is not None and r.ctr == c.ctr): raise Fail("it forwarded it")


@test("6", "does not forward a chunk of another network", "forwards")
def _(d):
    n = len(d.heard) + len(d.broken)
    d.put(encode(Net(b"\xa1\x15\0\x02", d.net.key), d.new(NOBODY, payload=text())))
    d.hear(3, lambda c: False)
    if any(c.opt != HELLO for c in d.heard[n:]) or len(d.heard) + len(d.broken) < n: raise Fail("it forwarded it")


@test("6", "uses the route that a neighbour announces, and is silent when it hears it go on", "forwards routes")
def _(d):
    far = station(20)
    d.put(hello(d, C, [(far, 1, 2)]))
    d.hear(0.5, lambda c: False)
    c = d.new(far, payload=text(), next=d.mac)
    d.put(c)
    r = forwarded(d, c)
    if not r: raise Fail("it did not forward it")
    if r.next != C: raise Fail("NEXT is not the neighbour that announced the destination")
    d.put(c.but(relay=C, next=far, ttl=c.ttl - 2))
    d.silence(5, "it repeated it after hearing it go on", lambda r: r.relay is not None and r.ctr == c.ctr)


@test("6", "if the next hop does not answer: the same bytes, three times at most, and then a flood", "forwards routes")
def _(d):
    mute, far = station(4), station(21)
    d.put(hello(d, mute, [(far, 1, 2)]))
    d.hear(0.5, lambda c: False)
    c, seen = d.new(far, payload=text(), next=d.mac), []
    d.put(c)
    while True:
        r = forwarded(d, c, 10)
        if not r: break
        seen.append(r)
    if not seen: raise Fail("it did not forward it")
    to_next, flood = [r for r in seen if r.next], [r for r in seen if not r.next]
    if len(to_next) > 3: raise Fail("%d times to the same neighbour" % len(to_next))
    if len({r.raw for r in to_next}) > 1: raise Fail("a repetition is not the same bytes")
    if not flood: raise Fail("it gave up without flooding it")
    if len(flood) > 1: raise Fail("it flooded it %d times" % len(flood))


@test("6", "confirms again, with TTL 1, what it had already forwarded", "forwards routes", "should")
def _(d):
    c = d.new(NOBODY, payload=text(), next=d.mac)
    d.put(c)
    if not forwarded(d, c): raise Fail("it did not forward it")
    d.hear(3, lambda c: False)
    d.put(c)
    r = d.hear(5, lambda r: r.relay is not None and r.ctr == c.ctr)
    if not r: raise Fail("it kept silent, and whoever repeats will think that the link is broken")
    if r.ttl != 1 or r.next: raise Fail("TTL %d and NEXT %s: others would forward it again" % (r.ttl, r.next and r.next.hex()))


@test("3", "does not forward, since it says that it does not", "silent")
def _(d):
    a, b = d.new(NOBODY, payload=text()), d.new(NOBODY, payload=text(), next=d.mac)
    d.put(a)
    d.put(b)
    if d.hear(5, lambda r: r.relay is not None): raise Fail("it forwarded")


# ---------------------------------------------------------------- as origin
def reply(d, c, wrong=0):
    d.put(d.new(c.origin, c.dest, opt=ACK, id=c.id, seq=c.seq, att=c.att, payload=bytes([c.opt]) + (c.ctr + wrong).to_bytes(4, "big")))


def next_one(d, c):
    """The next fragment. If it is the same one again, our acknowledgement was lost"""
    for _ in range(12):
        r = d.hear(30, lambda r: r.opt == DATA and r.dest == A and r.relay is None)
        if not r or r.seq != c.seq: return r
        reply(d, r)


def mine(d, data):
    d.put(hello(d, A))
    d.hear(0.5, lambda c: False)
    d.tell("send", A.hex(":"), data.hex())
    c = d.hear(10, lambda c: c.opt == DATA and c.dest == A)
    if not c: raise Fail("asked to send, it transmitted nothing")
    return c


@test("7", "sends an acknowledged message, and stops when it is acknowledged", "user send")
def _(d):
    data = text()
    c = mine(d, data)
    if not c.ret: raise Fail("RET is 0")
    if c.payload != data or c.seq or c.more: raise Fail("the content is not what it was given")
    reply(d, c)
    d.silence(8, "it repeated it after the acknowledgement", lambda r: r.ctr == c.ctr)


@test("7", "repeats with ATT increased and the same counter while nobody answers", "user send")
def _(d):
    c = mine(d, text())
    seen, end = [c], time.monotonic() + 60 / d.speed
    while seen[-1].att < 3 and time.monotonic() < end:
        r = d.hear(20, lambda r: r.opt == DATA and r.dest == A and r.relay is None)
        if r: seen.append(r)
    reply(d, seen[-1])
    d.hear(1, lambda c: False)
    if any(r.id != c.id or r.ctr != c.ctr for r in seen): raise Fail("a repetition has another ID or another counter")
    atts = [r.att for r in seen]                                            # a copy for the next hop may come out after the next attempt
    if list(dict.fromkeys(atts)) != list(range(max(atts) + 1)): raise Fail("ATT goes " + " ".join(map(str, atts)))
    if max(atts) < 1: raise Fail("it did not repeat it")
    if any(atts.count(a) > 3 for a in atts): raise Fail("more than three times the same bytes")


@test("7", "is not deceived by an acknowledgement with another counter", "user send")
def _(d):
    c = mine(d, text())
    reply(d, c, wrong=1)
    r = d.hear(30, lambda r: r.opt == DATA and r.ctr == c.ctr and r.att > c.att)
    if r: reply(d, r)
    d.hear(1, lambda c: False)
    if not r: raise Fail("it took it as good")


@test("7", "splits a message of 500 bytes, and waits for each fragment", "user send")
def _(d):
    data = text(500)
    c, parts = mine(d, data), []
    if d.hear(0.3, lambda r: r.opt == DATA and r.seq != c.seq): raise Fail("the next fragment did not wait")
    while True:
        if c.seq != len(parts): raise Fail("fragment %d after %d" % (c.seq, len(parts) - 1))
        parts.append(c)
        reply(d, c)
        if not c.more: break
        c = next_one(d, c)
        if not c: raise Fail("fragment %d does not come" % len(parts))
    if b"".join(p.payload for p in parts) != data: raise Fail("the pieces do not make the message")
    if len({p.id for p in parts}) > 1: raise Fail("the fragments have different ID")
    if len({len(p.payload) for p in parts[:-1]}) > 1 or len(parts[-1].payload) > len(parts[0].payload): raise Fail("the fragments are not of the same size")
    d.hear(1, lambda c: False)


# ---------------------------------------------------------------- after a power cut
@test("4, 4.1", "after a power cut: no counter twice, and what was recorded before is not taken for new", "user restart")
def _(d):
    old = d.new(ret=1, payload=text())
    d.must_deliver(old)
    low, top, d.answers = d.new(ret=1, payload=text()), d.top, False
    try:
        d.tell("restart")
        h = d.hear(20, lambda c: c.opt == HELLO)
        if not h: raise Fail("it does not come back")
        if h.ctr <= top: raise Fail("it had used the counter %d, and now it uses %d" % (top, h.ctr))
        d.hear(1, lambda c: False)
        d.put(old)
        d.silence(3, "it acknowledged a message recorded before the cut", acknowledges(old))
        d.check_got(old.payload)
        # a new message of a node that lags behind
        q = None
        for att in range(4):
            low.att = att
            d.put(low)
            q = d.hear(4, lambda c: c.opt == FRESH and c.dest == A or acknowledges(low)(c))
            if q: break
        if not q: raise Fail("it does not ask about a message with an old counter")
        if q.opt == ACK: raise Fail("it accepted an old counter without asking")
        if not q.ret or q.payload or q.id != q.ctr & 127: raise Fail("its question does not have RET = 1, no payload, and its CTR as ID")
        d.put(d.answer(q, [low.ctr], wrong=1))
        d.silence(1, "it believed an answer to another question", acknowledges(low))
        d.put(d.answer(q, [low.ctr]))
        d.answers, d.pending = True, [low.ctr]
        if not d.hear(6, lambda c: c.opt == ACK and c.id == low.id) and not d.deliver(low): raise Fail("with a right answer, it does not accept the message")
        d.check_got(low.payload)
        d.put(old)
        d.hear(2, lambda c: False)
        d.check_got(old.payload)
    finally:
        d.answers = True


@test("2, 4", "every chunk transmitted during the examination is well formed, and no counter protects two contents")
def _(d):
    if d.broken: raise Fail("; ".join("%s: %s" % x for x in d.broken.items()))
    if not d.heard: raise Fail("it has transmitted nothing")


NOT_COVERED = "the radio (1), change of key (4.2), costs and expiry of routes (5), repeaters (3), couriers (8)"


def main():
    p = argparse.ArgumentParser(usage="conformance.py [--speed N] [--only WORD] [--report FILE] -- ADAPTER [ARGUMENTS]")
    p.add_argument("--speed", type=float, default=1, help="the clock of the device runs N times faster, if it is a program. Below 1, more patience with a slow one")
    p.add_argument("--only", default="", help="only the tests with this word in their title")
    p.add_argument("--report", help="writes the result in this file, in JSON")
    p.add_argument("--seed", type=int, default=None)
    p.add_argument("adapter", nargs="+")
    a = p.parse_args()
    seed = random.randrange(1 << 32) if a.seed is None else a.seed
    random.seed(seed)
    v = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../test-vectors/v3.json")))
    net = Net(bytes.fromhex(v["network_id"]), bytes.fromhex(v["key"]))
    for name in ("chunk_from_origin", "chunk_from_relay"):                 # the examiner, examined
        raw = bytes.fromhex(v[name])
        assert encode(net, decode(net, raw)) == raw, "the examiner itself fails the test vectors"
    d, results = Device(a.adapter, net, a.speed), []
    try:
        try: d.hello = d.hear(75 * a.speed, lambda c: c.opt == HELLO)
        except Fail as e: sys.exit(str(e))
        if not d.hello: sys.exit("No HELLO in 75 s. Is it in the network a1150001 with the key of the test vectors?" + "".join("\n%s: %s" % x for x in d.broken.items()))
        role, forwards = d.hello.payload[1], d.hello.payload[2]
        have = d.can | {"hello", "routes"} | ({"user"} if role in (0, 3) else set()) | {"forwards" if forwards else "silent"}
        print("device %s, %s%s; it can: %s; seed %d\n" % (d.mac.hex(":"), ROLES[role] if role < 4 else role, " that forwards" if forwards else "", " ".join(sorted(d.can)) or "-", seed))
        for section, title, needs, level, f in TESTS:
            if a.only not in title: continue
            why, missing = "", [n for n in needs if n not in have]
            if missing: result, why = "--", "not tested: " + {"user": "it is not a node", "forwards": "it says that it does not forward", "silent": "it says that it forwards"}.get(missing[0], "the adapter has no `%s`" % missing[0])
            else:
                try:
                    f(d)
                    result = "ok"
                except Fail as e: result, why = "FAIL" if level == "must" else "warn", str(e)
            results.append({"section": section, "rule": title, "level": level, "result": result, "why": why})
            if result != "--" or "not forward" not in why and "that it forwards" not in why:
                print("%-4s  %-8s %s%s" % (result, section, title, "\n               " + why if why else ""), flush=True)
    finally:
        d.p.terminate()
    n = {r: sum(x["result"] == r for x in results) for r in ("ok", "FAIL", "warn", "--")}
    print("\n%d correct, %d wrong, %d warnings, %d not tested\nOutside this examination: %s" % (n["ok"], n["FAIL"], n["warn"], n["--"], NOT_COVERED))
    if a.report:
        with open(a.report, "w") as f:
            json.dump({"protocol": 3, "device": d.mac.hex(":"), "seed": seed, "speed": a.speed, "outside": NOT_COVERED, "results": results}, f, indent=1)
    sys.exit(bool(n["FAIL"]))


if __name__ == "__main__":
    main()
