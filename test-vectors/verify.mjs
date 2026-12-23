// Opens the test vectors with the cryptography of Node.js, sharing no code with the C library: node verify.mjs
import { createCipheriv, createDecipheriv } from 'node:crypto';
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';

const v = JSON.parse(readFileSync(new URL('./v3.json', import.meta.url))), un = (s) => Buffer.from(s, 'hex');
const ecb = (k, b) => { const c = createCipheriv('aes-128-ecb', k, null).setAutoPadding(false); return Buffer.concat([c.update(b), c.final()]); };
const dbl = (b) => { const n = (BigInt('0x' + b.toString('hex')) << 1n); return un(((n & ((1n << 128n) - 1n)) ^ (n >> 128n ? 0x87n : 0n)).toString(16).padStart(32, '0')); };
const xor = (a, b) => Buffer.from(a.map((x, i) => x ^ b[i]));
function cmac(k, m) {                                             // RFC 4493
  const k1 = dbl(ecb(k, Buffer.alloc(16))), n = Math.max(1, Math.ceil(m.length / 16)), full = m.length && m.length % 16 === 0;
  const last = Buffer.alloc(16); m.copy(last, 0, (n - 1) * 16); if (!full) last[m.length % 16] = 0x80;
  let x = Buffer.alloc(16); for (let i = 0; i < n - 1; i++) x = ecb(k, xor(x, m.subarray(i * 16, i * 16 + 16)));
  return ecb(k, xor(x, xor(last, full ? k1 : dbl(k1))));
}
const kdf = (k, label, id) => cmac(k, Buffer.concat([Buffer.from([1]), Buffer.from(label), Buffer.from([0]), id, Buffer.from([0, 128])]));
const crc = (b) => b.reduce((c, x) => { c ^= x << 8; for (let i = 0; i < 8; i++) c = (c & 0x8000 ? c << 1 ^ 0x1021 : c << 1) & 0xffff; return c; }, 0xffff);

const id = un(v.network_id), key = un(v.key), enc = kdf(key, 'ARISR3-ENC', id), sig = kdf(key, 'ARISR3-SIG', id)[0];
for (const name of ['chunk_from_origin', 'chunk_from_relay']) {
  const b = un(v[name]), c1 = b.readUInt32BE(8), relayed = c1 >>> 16 & 1, at = 24 + 6 * (c1 >>> 20 & 255) + 6 * relayed, c2 = b.readUInt32BE(at);
  const data = b.subarray(at + 6, at + 6 + (c2 >>> 24) * 8), nhp = c2 >>> 9 & 1 ? 6 : 0, ctr = data.subarray(nhp, nhp + 4);
  assert.deepEqual([...b.subarray(4, 8)], [...Buffer.from('ARIS')].map((x) => x + sig & 255));
  assert.equal(crc(b.subarray(0, at + 4)), b.readUInt16BE(at + 4));
  assert.equal(crc(data), b.readUInt16BE(at + 6 + data.length));
  const w = (x) => { const o = Buffer.alloc(4); o.writeUInt32BE(x >>> 0); return o; };
  const aad = Buffer.concat([id, w(c1 & ~(1 << 16)), w(c2 & (7 << 21 | 7 << 18 | 1 << 10)), b.subarray(12, at - 6 * relayed)]);
  const d = createDecipheriv('aes-128-gcm', enc, Buffer.concat([un(v.origin), Buffer.alloc(2), ctr]), { authTagLength: 8 });
  const end = data.length - 8 - (c2 >>> 6 & 7);
  d.setAAD(aad); d.setAuthTag(data.subarray(end, end + 8));
  assert.equal(Buffer.concat([d.update(data.subarray(nhp + 4, end)), d.final()]).toString(), v.payload);
  assert.equal(ctr.readUInt32BE(), v.counter);
  console.log(`${name}: correct`);
}

const d = un(v.aris_data.hex), got = [];                           // ARIS Data: quantity, size and channel, value
for (let i = 0; i < d.length;) {
  const n = (d[i + 1] >> 5) + 1, at = i + 2;
  got.push([d[i], d[i + 1] & 31, d[i] === 48 ? `${d.readInt32BE(at)},${d.readInt32BE(at + 4)}` : d.readIntBE(at, n)]);
  i = at + n;
}
assert.deepEqual(got, v.aris_data.values);
console.log('aris_data: correct');
