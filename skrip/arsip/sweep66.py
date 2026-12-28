import re, sys, struct
H = '/data/data/com.termux/files/home/'
P = '/storage/emulated/0/IDM/PSP/GAME/NFSU2VIEW/pack.n2pk'
ISO = '/storage/emulated/0/MostWanted/NFSBLACKp.iso'
sys.path.insert(0, H + 'OpenUG2-PSP-040/tools')
import convert_audio as ca

base_iso = {}
for l in open(H + 'mw_list.txt'):
    m = re.match(r'(\d+) (\d+) NFS/ZZDATA(\d+)\.BIN', l)
    if m: base_iso[int(m[3])] = int(m[2]) * 2048
rows = {l.split(',')[0]: l.strip().split(',') for l in open(H + 'mw_idx.csv')}
r = None
for ext in ('gin', 'GIN'):
    v = 0xFFFFFFFF
    for c in ('SOUND\\ENGINE\\GIN_TVR_CERBERA.' + ext).encode():
        v = (v * 33 + c) & 0xFFFFFFFF
    r = r or rows.get('%08x' % v)
if not r or r[4] != '75736e47':
    sys.exit('GIN tidak ketemu di indeks, tidak diubah')
with open(ISO, 'rb') as f:
    f.seek(base_iso[int(r[1])] + int(r[2]) * 2048)
    data = f.read(int(r[3]))
ca.archived = lambda game, path: data
blob, info = ca.sweep(None, 'GIN_TVR_Cerbera')
rmin, rmax = [float(round(x)) for x in struct.unpack_from('<2f', blob, 4)]

buf = open(P, 'rb').read()
n, tl = struct.unpack_from('<II', buf, 8)
pos, items = 16, {}
for i in range(n):
    off, size, nl = struct.unpack_from('<IIH', buf, pos)
    items[buf[pos+10:pos+10+nl].decode('latin1')] = (off, size, pos)
    pos = (pos + 10 + nl + 3) & ~3
aems = [v for k, v in items.items() if k.startswith('aems-')]
base = next(c for c in (0, 16+tl, (16+tl+15) & ~15) if all(buf[c+v[0]:c+v[0]+4] == b'N2AB' for v in aems))
coff = next(v for k, v in items.items() if k.endswith('carsnd.n2cs'))[0]
row = base + coff + 12 + 46*20 + 4 + 33*16 + 4 + 38*80
old = buf[row:row+80]
off, size, p = items['engine-Hummer.n2en']
name = old[:32].split(b'\0')[0]
if (off, size) != (69546960, 324962) or old[32] != 38 or name != b'Honda_S2000_5zigen' or not rmax > rmin:
    sys.exit('data tidak sesuai harapan: %d %d %d %s, tidak diubah' % (off, size, old[32], name))
print('ASLI engine-Hummer:', off, size)
print('ASLI baris38:', old.hex())
d = bytearray(old)
d[:32] = b'Hummer'.ljust(32, b'\0')
struct.pack_into('<2f', d, 36, rmax, rmin)
new = (len(buf) + 15) & ~15
with open(P, 'r+b') as f:
    f.seek(len(buf))
    f.write(bytes(new - len(buf)) + blob)
    f.seek(p)
    f.write(struct.pack('<II', new - base, len(blob)))
    f.seek(row)
    f.write(d)
print('TERPASANG sweep:', new - base, len(blob), 'rpm', rmax, rmin)
