import zipfile, os
H = '/data/data/com.termux/files/home/'
P = '/storage/emulated/0/IDM/PSP/GAME/NFSU2VIEW/pack.n2pk'
D = '/storage/emulated/0/Download/CarreraGT/'
Z = D + 'backup_audio_m3gtr.zip'
old = open(H + 'backup_audio.py').read()
baca = old[old.index('def baca(buf):'):old.index("if __name__ == '__main__':\n    here")]
PULIH = '''import struct, os
P = '/storage/emulated/0/IDM/PSP/GAME/NFSU2VIEW/pack.n2pk'
E = 12 + 46*20 + 4
BAGIAN = [(E + 14*16, 16), (E + 25*16, 16), (E + 33*16 + 4 + 38*80, 80)]
''' + baca + '''if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    def ambil(k): return open(os.path.join(here, k), 'rb').read()
    buf = open(P, 'rb').read()
    items, base = baca(buf)
    coff = base + items['carsnd.n2cs'][0]
    tabel = ambil('rx7_tabel.bin')
    with open(P, 'r+b') as f:
        end = len(buf)
        for k in ('aems-38.n2ab', 'engine-Hummer.n2en'):
            new = ambil(k)
            off, size, p = items[k]
            if buf[base+off:base+off+size] == new: continue
            at = (end + 15) & ~15
            f.seek(end)
            f.write(bytes(at - end) + new)
            end = at + len(new)
            f.seek(p)
            f.write(struct.pack('<II', at - base, len(new)))
        i = 0
        for pos, size in BAGIAN:
            f.seek(coff + pos)
            f.write(tabel[i:i+size])
            i += size
    print('suara RX-7 dipulihkan')
'''
ns = {'__name__': 'backup'}
exec(PULIH, ns)
buf = open(P, 'rb').read()
items, base = ns['baca'](buf)
for k, s in (('aems-38.n2ab', 113742), ('engine-Hummer.n2en', 333524)):
    if items[k][1] != s: raise SystemExit('ukuran %s tidak sesuai, zip lama tidak diubah' % k)
coff = base + items['carsnd.n2cs'][0]
with zipfile.ZipFile(Z, 'w', zipfile.ZIP_DEFLATED) as z:
    for k in ('aems-38.n2ab', 'engine-Hummer.n2en'):
        off, size, p = items[k]
        z.writestr(k, buf[base+off:base+off+size])
    z.writestr('rx7_tabel.bin', b''.join(buf[coff+p:coff+p+s] for p, s in ns['BAGIAN']))
    z.writestr('pulihkan.py', PULIH)
    z.write(D + 'bankmw/CAR_66_EE.wav', 'contoh_suara_M3GTR.wav')
with zipfile.ZipFile(Z) as z:
    print('rusak:', z.testzip(), '| isi:', z.namelist())
print('JADI', Z, os.path.getsize(Z), 'B')
