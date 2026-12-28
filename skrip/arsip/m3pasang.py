import struct
H = '/data/data/com.termux/files/home/'
P = '/storage/emulated/0/IDM/PSP/GAME/NFSU2VIEW/pack.n2pk'

m = {}
exec(open(H + 'm3wav.py').read().split('for n in (49')[0], m)
blob = m['build'](m['ca'], 49)

buf = open(P, 'rb').read()
n, tl = struct.unpack_from('<II', buf, 8)
pos, items = 16, {}
for i in range(n):
    off, size, nl = struct.unpack_from('<IIH', buf, pos)
    items[buf[pos+10:pos+10+nl].decode('latin1')] = (off, size, pos)
    pos = (pos + 10 + nl + 3) & ~3
aems = [v for k, v in items.items() if k.startswith('aems-')]
base = next(c for c in (0, 16+tl, (16+tl+15) & ~15) if all(buf[c+v[0]:c+v[0]+4] == b'N2AB' for v in aems))
coff, csize, _ = next(v for k, v in items.items() if k.endswith('carsnd.n2cs'))
d = bytearray(buf[base+coff:base+coff+csize])

E = 12 + 46*20 + 4
R = E + 33*16 + 4
rx, hm = E + 25*16, E + 14*16
if d[rx:rx+16].hex() != '0a0106000b0107000b02080001030800' or d[hm] != 38 or d[R+3*80+32] != 3:
    raise SystemExit('data tidak sesuai harapan, tidak ada yang diubah')

off38, size38, p38 = items['aems-38.n2ab']
print('ASLI aems-38:', off38, size38)
print('ASLI entri14:', d[hm:hm+16].hex())
print('ASLI entri25:', d[rx:rx+16].hex())
print('ASLI baris38:', d[R+38*80:R+39*80].hex())

d[hm:hm+4] = d[hm+4:hm+8]
d[R+38*80:R+39*80] = d[R+3*80:R+4*80]
d[R+38*80+32] = 38
for j in range(4):
    d[rx+j*4] = 38

new = (len(buf) + 15) & ~15
with open(P, 'r+b') as f:
    f.seek(len(buf))
    f.write(bytes(new - len(buf)) + blob)
    f.seek(p38)
    f.write(struct.pack('<II', new - base, len(blob)))
    f.seek(base + coff)
    f.write(d)
print('TERPASANG aems-38:', new - base, len(blob))
