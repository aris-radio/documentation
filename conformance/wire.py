"""The chunk of the specification (sections 2 and 4), written from its text and from nothing else.

Slow and simple on purpose: it is here to judge other implementations, not to be used in one. It does not share a line with lib-protoarisr-c."""
from dataclasses import dataclass, field, replace

BROADCAST = b"\xff" * 6
DATA, ACK, HELLO, COURIER, FRESH, ADMIN, TYPED = range(7)


# ---- AES-128 (FIPS 197), only the direction that CMAC and GCM need ----
def _times2(a): return (a << 1 ^ (0x11B if a & 0x80 else 0)) & 0xFF


def _sbox():
    box, p, q = [0x63] * 256, 1, 1
    while True:
        p ^= _times2(p)                                                     # p times 3
        q ^= q << 1; q ^= q << 2; q ^= q << 4; q &= 0xFF                      # q divided by 3
        if q & 0x80: q ^= 0x09
        x = q
        for i in range(1, 5): x ^= (q << i | q >> (8 - i)) & 0xFF
        box[p] = x ^ 0x63
        if p == 1: return box


S = _sbox()


def aes(key, block):
    w, rcon = [key[i:i + 4] for i in range(0, 16, 4)], 1
    for i in range(4, 44):
        t = w[i - 1]
        if i % 4 == 0:
            t = bytes([S[t[1]] ^ rcon, S[t[2]], S[t[3]], S[t[0]]])
            rcon = _times2(rcon)
        w.append(bytes(a ^ b for a, b in zip(w[i - 4], t)))
    k = [b"".join(w[i:i + 4]) for i in range(0, 44, 4)]
    s = [a ^ b for a, b in zip(block, k[0])]
    for r in range(1, 11):
        s = [S[s[(i + 4 * (i % 4)) % 16]] for i in range(16)]                 # SubBytes and ShiftRows
        if r < 10:
            m = []
            for c in range(0, 16, 4):
                a, x = s[c:c + 4], s[c] ^ s[c + 1] ^ s[c + 2] ^ s[c + 3]
                m += [a[i] ^ x ^ _times2(a[i] ^ a[(i + 1) % 4]) for i in range(4)]
            s = m
        s = [a ^ b for a, b in zip(s, k[r])]
    return bytes(s)


def cmac(key, msg):                                                         # RFC 4493
    def double(b):
        n = int.from_bytes(b, "big") << 1
        return ((n ^ 0x87 if n >> 128 else n) & (1 << 128) - 1).to_bytes(16, "big")
    k = double(aes(key, bytes(16)))
    if len(msg) == 0 or len(msg) % 16:
        k, msg = double(k), msg + b"\x80" + bytes(-(len(msg) + 1) % 16)
    msg = msg[:-16] + bytes(a ^ b for a, b in zip(msg[-16:], k))
    x = bytes(16)
    for i in range(0, len(msg), 16):
        x = aes(key, bytes(a ^ b for a, b in zip(x, msg[i:i + 16])))
    return x


def gcm(key, nonce, aad, text, opening=False):
    """(the other text, tag of 16 bytes), with a nonce of 12 bytes. SP 800-38D"""
    h = int.from_bytes(aes(key, bytes(16)), "big")
    stream = b"".join(aes(key, nonce + (i + 2).to_bytes(4, "big")) for i in range(-(-len(text) // 16)))
    out = bytes(a ^ b for a, b in zip(text, stream))
    secret, y = text if opening else out, 0
    data = aad + bytes(-len(aad) % 16) + secret + bytes(-len(secret) % 16) + (len(aad) * 8).to_bytes(8, "big") + (len(text) * 8).to_bytes(8, "big")
    for i in range(0, len(data), 16):
        x, v, y = y ^ int.from_bytes(data[i:i + 16], "big"), h, 0
        for bit in range(127, -1, -1):
            if x >> bit & 1: y ^= v
            v = v >> 1 ^ (0xE1 << 120 if v & 1 else 0)
    return out, bytes(a ^ b for a, b in zip(y.to_bytes(16, "big"), aes(key, nonce + b"\0\0\0\1")))


def crc16(data):
    c = 0xFFFF
    for b in data:
        c ^= b << 8
        for _ in range(8): c = (c << 1 ^ (0x1021 if c & 0x8000 else 0)) & 0xFFFF
    return c


# ---- the chunk ----
class Bad(Exception):
    pass


@dataclass
class Net:
    id: bytes
    key: bytes

    def __post_init__(self):
        def derive(label): return cmac(self.key, b"\x01" + label + b"\0" + self.id + b"\0\x80")
        self.enc, sig = derive(b"ARISR3-ENC"), derive(b"ARISR3-SIG")[0]
        self.aris = bytes((c + sig) & 0xFF for c in b"ARIS")


@dataclass
class Chunk:
    origin: bytes
    dest: bytes
    opt: int = DATA
    payload: bytes = b""
    ctr: int = 0
    id: int = 0
    seq: int = 0
    ret: int = 0
    more: int = 0
    att: int = 0
    ttl: int = 7
    urg: int = 0
    extra: list = field(default_factory=list)
    relay: bytes = None                                                    # R, with FROM
    next: bytes = None                                                     # NEXT, with NHP
    ver: int = 3
    neg_freq: int = 0
    reserved: int = 0
    sealed: bytes = b""                                                     # ciphertext and tag, as received

    def but(self, **changes):
        return replace(self, **changes)


def _nonce(c): return c.origin + b"\0\0" + c.ctr.to_bytes(4, "big")


def _aad(net, ctrl, ctrl2, c):
    return net.id + (ctrl & ~(1 << 16)).to_bytes(4, "big") + (ctrl2 & 0x00FC0400).to_bytes(4, "big") + c.origin + c.dest + b"".join(c.extra)


def encode(net, c):
    ctrl = c.ver << 28 | len(c.extra) << 20 | c.opt << 17 | (c.relay is not None) << 16 | c.seq << 10 | c.ret << 9 | c.more << 8 | c.id << 1 | 1
    size = (6 if c.next else 0) + 4 + len(c.payload) + 8
    pad = -size % 8
    ctrl2 = (size + pad) // 8 << 24 | 1 << 23 | c.neg_freq << 21 | 1 << 18 | c.ttl << 14 | c.att << 11 | c.urg << 10 | bool(c.next) << 9 | pad << 6 | c.reserved
    text, tag = gcm(net.enc, _nonce(c), _aad(net, ctrl, ctrl2, c), c.payload)
    head = net.id + net.aris + ctrl.to_bytes(4, "big") + c.origin + c.dest + b"".join(c.extra) + (c.relay or b"") + ctrl2.to_bytes(4, "big")
    data = (c.next or b"") + c.ctr.to_bytes(4, "big") + text + tag[:8] + bytes(pad)
    return head + crc16(head).to_bytes(2, "big") + data + crc16(data).to_bytes(2, "big") + net.id


def decode(net, raw):
    """In the order of section 2.4. Bad says what is wrong."""
    def check(ok, what):
        if not ok: raise Bad(what)
    check(len(raw) <= 255, "longer than 255 bytes")
    check(raw[:4] == net.id, "ID of another network")
    check(raw[4:8] == net.aris, "signature")
    check(len(raw) >= 38, "shorter than the shortest chunk")
    ctrl = int.from_bytes(raw[8:12], "big")
    check(ctrl >> 28 == 3, "version")
    check(ctrl & 1, "MH = 0")
    n, has_relay = ctrl >> 20 & 255, ctrl >> 16 & 1
    check(n <= 8, "more than 8 additional destinations")
    at = 24 + 6 * n
    c = Chunk(raw[12:18], raw[18:24], ctrl >> 17 & 7, seq=ctrl >> 10 & 63, ret=ctrl >> 9 & 1, more=ctrl >> 8 & 1, id=ctrl >> 1 & 127,
              extra=[raw[24 + 6 * i:30 + 6 * i] for i in range(n)])
    if has_relay:
        c.relay, at = raw[at:at + 6], at + 6
    ctrl2, end = int.from_bytes(raw[at:at + 4], "big"), at + 6
    size, pad, nhp = (ctrl2 >> 24) * 8, ctrl2 >> 6 & 7, ctrl2 >> 9 & 1
    check(len(raw) == end + size + 6, "length %d, and its fields say %d" % (len(raw), end + size + 6))
    check(crc16(raw[:at + 4]) == int.from_bytes(raw[at + 4:end], "big"), "CRCH")
    data = raw[end:end + size]
    check(raw[-4:] == net.id, "end mark")
    check(crc16(data) == int.from_bytes(raw[end + size:-4], "big"), "CRCD")
    check(ctrl2 >> 23 & 1, "FEAT = 0")
    check(ctrl2 >> 18 & 7 == 1, "SEC is not 1 in a network with a key")
    check(size >= 6 * nhp + 12 + pad, "DATA too short")
    check(not any(data[size - pad:]), "PAD is not zeros")
    check(not c.origin[0] & 1, "the origin is a group address")
    c.ttl, c.att, c.urg, c.neg_freq, c.reserved = ctrl2 >> 14 & 15, ctrl2 >> 11 & 7, ctrl2 >> 10 & 1, ctrl2 >> 21 & 3, ctrl2 & 63
    if nhp:
        c.next, data = data[:6], data[6:]
        check(not c.next[0] & 1, "NEXT is a group address")
    if pad:
        data = data[:-pad]
    c.ctr, c.sealed = int.from_bytes(data[:4], "big"), data[4:]
    c.payload, tag = gcm(net.enc, _nonce(c), _aad(net, ctrl, ctrl2, c), c.sealed[:-8], opening=True)
    check(tag[:8] == c.sealed[-8:], "TAG")
    return c


def fix_crc(raw):
    """The same bytes with both CRC right, as somebody without the key can leave them"""
    ctrl = int.from_bytes(raw[8:12], "big")
    at = 28 + 6 * (ctrl >> 20 & 255) + 6 * (ctrl >> 16 & 1)
    if at + 8 > len(raw): return raw
    raw = raw[:at] + crc16(raw[:at]).to_bytes(2, "big") + raw[at + 2:]
    return raw[:-6] + crc16(raw[at + 2:-6]).to_bytes(2, "big") + raw[-4:]
