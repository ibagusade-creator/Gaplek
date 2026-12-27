import zipfile, os
P = '/storage/emulated/0/IDM/PSP/GAME/NFSU2VIEW/pack.n2pk'
D = '/storage/emulated/0/Download/CarreraGT/'
Z = D + 'backup_audio_m3gtr.zip'
PULIH = r'''import struct, os
P = '/storage/emulated/0/IDM/PSP/GAME/NFSU2VIEW/pack.n2pk'
NAMES = ['aems-38.n2ab', 'engine-Hummer.n2en', 'aems-03.n2ab', 'engine-Honda_S2000_5zigen.n2en', 'carsnd.n2cs']

def baca(buf):
    n, tl = struct.unpack_from('<II', buf, 8)
    pos, items = 16, {}
    for i in range(n):
        off, size, nl = struct.unpack_from('<IIH', buf, pos)
        name = buf[pos+10:pos+10+nl].decode('latin1')
        if name.endswith('carsnd.n2cs'): name = 'carsnd.n2cs'
        items[name] = (off, size, pos)
        pos = (pos + 10 + nl + 3) & ~3
    aems = [v for k, v in items.items() if k.startswith('aems-')]
    base = next(c for c in (0, 16+tl, (16+tl+15) & ~15) if all(buf[c+v[0]:c+v[0]+4] == b'N2AB' for v in aems))
    return items, base

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    new = {k: open(os.path.join(here, k), 'rb').read() for k in NAMES}
    buf = open(P, 'rb').read()
    items, base = baca(buf)
    if any(k not in items for k in NAMES) or items['carsnd.n2cs'][1] != len(new['carsnd.n2cs']):
        raise SystemExit('pack.n2pk tidak sesuai, tidak diubah')
    with open(P, 'r+b') as f:
        end = len(buf)
        for k in NAMES:
            off, size, p = items[k]
            if buf[base+off:base+off+size] == new[k]:
                print('sudah sama:', k)
                continue
            if k == 'carsnd.n2cs':
                f.seek(base + off)
                f.write(new[k])
            else:
                at = (end + 15) & ~15
                f.seek(end)
                f.write(bytes(at - end) + new[k])
                end = at + len(new[k])
                f.seek(p)
                f.write(struct.pack('<II', at - base, len(new[k])))
            print('dipulihkan:', k)
'''
ns = {'__name__': 'backup'}
exec(PULIH, ns)
buf = open(P, 'rb').read()
items, base = ns['baca'](buf)
harap = {'aems-38.n2ab': 113742, 'engine-Hummer.n2en': 333524, 'aems-03.n2ab': 93703, 'engine-Honda_S2000_5zigen.n2en': 321972}
for k, s in harap.items():
    if items[k][1] != s: raise SystemExit('ukuran %s tidak sesuai, zip tidak dibuat' % k)
with zipfile.ZipFile(Z, 'w', zipfile.ZIP_DEFLATED) as z:
    for k in ns['NAMES']:
        off, size, p = items[k]
        z.writestr(k, buf[base+off:base+off+size])
    z.writestr('pulihkan.py', PULIH)
    z.write(D + 'bankmw/CAR_66_EE.wav', 'contoh_suara_M3GTR.wav')
with zipfile.ZipFile(Z) as z:
    print('rusak:', z.testzip(), '| isi:', z.namelist())
print('JADI', Z, os.path.getsize(Z), 'B')
