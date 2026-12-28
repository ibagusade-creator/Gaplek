"""Cari dan ekstrak mobil NFS MW (Xbox).
Pola: hash(CARS\\NAMA\\FILE.BIN) -> mw_idx.csv (hash, no ZZDATA, sektor, ukuran)
      posisi di ISO = sektor ZZDATA (mw_list.txt) * 2048 + sektor * 2048
Pakai: mobil_mw.py cari [kata]
       mobil_mw.py ambil NAMA [NAMA...]
"""
import re
import sys
from pathlib import Path

HOME = Path('/data/data/com.termux/files/home')
ALAT = HOME / 'OpenUG2-PSP-040/tools/ekstrak_mw'
ISO = '/storage/emulated/0/MostWanted/NFSBLACKp.iso'
OUT = Path('/storage/emulated/0/Download/MW_ekstrak')
FILE = ('GEOMETRY', 'TEXTURES', 'VINYLS')
MOBIL = '''911GT2 911TURBO 997S A3 A4 BMWM3 BMWM3GTR BMWM3GTRE46 CAMARO CARRERAGT CAYMANS CLIO CLK500
COBALTSS CORVETTE CORVETTEC6R CTS DB9 ECLIPSEGT ELISE FORDGT GALLARDO GTI GTO IMPREZAWRX IS300
LANCEREVO8 MONARO MURCIELAGO MUSTANGGT PUNTO RX7 RX8 SL500 SL65 SLR SUPRA TT VIPER'''.split()


def buka(nama):
    for p in (ALAT / nama, HOME / nama):
        if p.exists():
            return open(p)
    sys.exit('File tidak ada: ' + nama)


def hash_nama(s):
    v = 0xFFFFFFFF
    for c in s.encode():
        v = (v * 33 + c) & 0xFFFFFFFF
    return v


def baca_indeks():
    rows = {}
    with buka('mw_idx.csv') as f:
        for baris in f:
            x = baris.strip().split(',')
            try:
                rows[int(x[0], 16)] = (int(x[1]), int(x[2]), int(x[3]))
            except (ValueError, IndexError):
                pass
    return rows


def info(rows, mobil):
    hasil = {}
    for f in FILE:
        h = hash_nama('CARS\\%s\\%s.BIN' % (mobil, f))
        if h in rows:
            hasil[f] = rows[h]
    return hasil


def cari(rows, kata):
    calon = [m for m in MOBIL if kata in m]
    if kata and kata not in calon:
        calon.append(kata)
    ketemu = 0
    for m in calon:
        r = info(rows, m)
        if r:
            ketemu += 1
            print(m, ' '.join('%s=%dKB' % (f, v[2] // 1024) for f, v in r.items()))
    print('Ketemu:', ketemu)


def ambil(rows, daftar):
    base = {}
    with buka('mw_list.txt') as f:
        for baris in f:
            x = re.match(r'(\d+) (\d+) NFS/ZZDATA(\d+)\.BIN', baris)
            if x:
                base[int(x[3])] = int(x[2]) * 2048
    with open(ISO, 'rb') as iso:
        for m in daftar:
            r = info(rows, m)
            if not r:
                print(m, 'TIDAK KETEMU')
                continue
            d = OUT / m
            d.mkdir(parents=True, exist_ok=True)
            for f, (z, s, n) in r.items():
                iso.seek(base[z] + s * 2048)
                (d / ('%s_%s.BIN' % (m, f))).write_bytes(iso.read(n))
                print(m, f, n, '->', d)


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ('cari', 'ambil'):
        sys.exit(__doc__)
    arg = [a.upper() for a in sys.argv[2:]]
    rows = baca_indeks()
    if sys.argv[1] == 'cari':
        cari(rows, arg[0] if arg else '')
    else:
        ambil(rows, arg)


if __name__ == '__main__':
    main()
