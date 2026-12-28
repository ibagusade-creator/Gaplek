import struct
H = '/data/data/com.termux/files/home/'
P = '/storage/emulated/0/IDM/PSP/GAME/NFSU2VIEW/pack.n2pk'
m = {}
exec(open(H + 'm3wav.py').read().split('for n in (49')[0], m)
blob = m['build'](m['ca'], 66)
buf = open(P, 'rb').read()
n, tl = struct.unpack_from('<II', buf, 8)
pos, items = 16, {}
for i in range(n):
    off, size, nl = struct.unpack_from('<IIH', buf, pos)
    items[buf[pos+10:pos+10+nl].decode('latin1')] = (off, size, pos)
    pos = (pos + 10 + nl + 3) & ~3
aems = [v for k, v in items.items() if k.startswith('aems-')]
base = next(c for c in (0, 16+tl, (16+tl+15) & ~15) if all(buf[c+v[0]:c+v[0]+4] == b'N2AB' for v in aems))
off, size, p = items['aems-38.n2ab']
if (off, size) != (136236096, 106047):
    raise SystemExit('aems-38 tidak sesuai harapan: %d %d, tidak diubah' % (off, size))
new = (len(buf) + 15) & ~15
with open(P, 'r+b') as f:
    f.seek(len(buf))
    f.write(bytes(new - len(buf)) + blob)
    f.seek(p)
    f.write(struct.pack('<II', new - base, len(blob)))
print('TERPASANG aems-38:', new - base, len(blob))
