import struct
buf = open('/storage/emulated/0/IDM/PSP/GAME/NFSU2VIEW/pack.n2pk', 'rb').read()
magic, ver, n, tl = struct.unpack_from('<4sIII', buf, 0)
pos, items = 16, {}
for i in range(n):
    off, size, nl = struct.unpack_from('<IIH', buf, pos)
    items[buf[pos+10:pos+10+nl].decode('latin1')] = (off, size)
    pos = (pos + 10 + nl + 3) & ~3
aems = [v for k, v in items.items() if k.startswith('aems-')]
base = next(c for c in (0, 16+tl, (16+tl+15) & ~15) if all(buf[c+o:c+o+4] == b'N2AB' for o, s in aems))
off, size = next(v for k, v in items.items() if k.endswith('carsnd.n2cs'))
d = buf[base+off:base+off+size]
print('MOBIL')
for i in range(46):
    r = d[12+i*20:32+i*20]
    print(i, r[:12].split(b'\0')[0].decode('latin1'), r.hex())
print('BARIS')
for k in range(43):
    r = d[12+46*20+4+33*16+4+k*80:][:80]
    print(k, 'bank', struct.unpack_from('<i', r, 32)[0], r[:32].split(b'\0')[0].decode('latin1'))
