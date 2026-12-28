#!/bin/bash
set -e
S=~/paket_src
mkdir -p "$S"
cat > "$S/pasang.py" <<'PYINSTALL'
#!/usr/bin/env python3
"""Pemasang mod Carrera GT (ganti 3000GT) untuk NFSU2 PSP (OpenUG2-PSP).
Pasang   : bash pasang.sh [folder_game]
Pulihkan : bash pasang.sh --pulihkan [folder_game]
Tutup PPSSPP penuh sebelum menjalankan."""
import os, shutil, struct, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARGS = sys.argv[1:]
RESTORE = '--pulihkan' in ARGS
ARGS = [a for a in ARGS if a != '--pulihkan']
GAME = Path(ARGS[0] if ARGS else '/storage/emulated/0/IDM/PSP/GAME/NFSU2VIEW')
PACK = GAME / 'pack.n2pk'
BAK = GAME / 'pack.n2pk.sebelum-mod'
NEW = GAME / 'pack.n2pk.baru'
ORIG = {'car-3000GT-detail.n2pv': 627952, 'car-3000GT.n2pv': 341392, 'car-3000GT.n2pl': 100000,
        'carsnd.n2cs': 8896, 'engine-Honda_S2000_5zigen.n2en': 291102, 'skin-3000GT.n2sk': 66576}
REP = {}
A = lambda v: (v + 15) & ~15


def die(m):
    if NEW.exists():
        NEW.unlink()
    sys.exit('BERHENTI: ' + m)


def load_rep():
    for n in ORIG:
        p = HERE / 'data' / ('skin-blank.n2sk' if n == 'skin-3000GT.n2sk' else n)
        if not p.exists():
            die('berkas paket hilang: ' + p.name)
        REP[n] = p.read_bytes()
    if len(REP['skin-3000GT.n2sk']) != 66576:
        die('skin kosong salah ukuran')


def load_patch(p):
    d = p.read_bytes()
    if d[:4] != b'N2PT':
        die('tambalan rusak: ' + p.name)
    n, nl, size = struct.unpack_from('<IHI', d, 4)
    pos = 14
    name = d[pos:pos + nl].decode()
    pos += nl
    segs = []
    for _ in range(n):
        off, ln = struct.unpack_from('<II', d, pos)
        pos += 8
        segs.append((off, d[pos:pos + ln], d[pos + ln:pos + 2 * ln]))
        pos += 2 * ln
    return name, size, segs


def patch_state(name, size, segs):
    t = GAME / name
    if not t.exists():
        die('tidak ada ' + name + ' di ' + str(GAME))
    if t.stat().st_size != size:
        die(name + ': ukuran beda (harus ' + str(size) + ')')
    st = set()
    with t.open('rb') as f:
        for off, old, new in segs:
            f.seek(off)
            cur = f.read(len(old))
            st.add('old' if cur == old else 'new' if cur == new else 'x')
    if 'x' in st or len(st) > 1:
        die(name + ': isi tidak cocok (bukan 3000GT asli, atau sudah diubah mod lain)')
    return 'new' if st == {'new'} else 'old'


def write_patch(name, segs, to):
    with (GAME / name).open('r+b') as f:
        for off, old, new in segs:
            f.seek(off)
            f.write(new if to == 'new' else old)


def parse(tab, count):
    ents, p = [], 0
    while p + 10 <= len(tab) and len(ents) < count:
        off, size, nl = struct.unpack_from('<IIH', tab, p)
        ents.append([tab[p + 10:p + 10 + nl].decode('latin1'), 16 + p, off, size])
        p += (10 + nl + 3) & ~3
    return ents, p


def read_layout(path):
    with path.open('rb') as src:
        magic, ver, count, tsize = struct.unpack('<4sIII', src.read(16))
        ents, p = parse(src.read(tsize), count)
    ds = A(16 + tsize)
    order = sorted(ents, key=lambda e: e[2])
    cur, bad = ds, 0
    for e in order:
        if e[2] != A(cur):
            bad += 1
        cur = e[2] + e[3]
    total = path.stat().st_size
    if magic != b'N2PK' or len(ents) != count or p != tsize or order[0][2] != ds or bad or not (cur <= total <= A(cur)):
        die('tata letak pack tidak dikenal')
    return ents, ds, order, total, count, tsize


def pack_state(ents):
    st = set()
    with PACK.open('rb') as f:
        for n, data in REP.items():
            e = [x for x in ents if x[0] == n]
            if not e:
                die('entri tidak ada di pack: ' + n)
            e = e[0]
            if e[3] == len(data):
                f.seek(e[2])
                st.add('new' if f.read(e[3]) == data else ('old' if e[3] == ORIG[n] else 'x'))
            else:
                st.add('old' if e[3] == ORIG[n] else 'x')
    return st


def rebuild(ents, ds, order, total):
    free = shutil.disk_usage(str(GAME)).free
    if free < total + 2 ** 20:
        die('ruang kosong kurang (perlu sekitar %d MB)' % (total // 2 ** 20 + 2))
    plan = []
    with PACK.open('rb') as s:
        head = bytearray(s.read(ds))
        pos = ds
        for e in order:
            d = REP.get(e[0])
            ns = len(d) if d is not None else e[3]
            plan.append((e, d, pos, ns))
            struct.pack_into('<II', head, e[1], pos, ns)
            pos = A(pos + ns)
        with NEW.open('wb') as o:
            o.write(head)
            for e, d, no, ns in plan:
                if d is not None:
                    o.write(d)
                else:
                    s.seek(e[2])
                    left = ns
                    while left:
                        c = s.read(min(left, 1 << 22))
                        o.write(c)
                        left -= len(c)
                o.write(bytes(A(no + ns) - (no + ns)))
    return plan


def verify(plan, ds, count, tsize):
    with NEW.open('rb') as nf, PACK.open('rb') as s:
        h2 = nf.read(ds)
        got, _ = parse(h2[16:16 + tsize], count)
        exp = {e[0]: (no, ns) for e, d, no, ns in plan}
        if not (len(got) == count and all(exp[g[0]] == (g[2], g[3]) for g in got)):
            die('tabel pack baru tidak cocok')
        for e, d, no, ns in plan:
            nf.seek(no)
            g = nf.read(ns)
            if d is None:
                s.seek(e[2])
                ok = g == s.read(ns)
            else:
                ok = g == d
            if not ok:
                die('entri tidak identik: ' + e[0])


def main():
    if not PACK.exists():
        die('pack.n2pk tidak ada di ' + str(GAME))
    patches = [load_patch(p) for p in sorted((HERE / 'tambal').glob('*.bin'))]
    if RESTORE:
        sts = [patch_state(n, s, g) for n, s, g in patches]
        for (n, s, g), st in zip(patches, sts):
            if st == 'new':
                write_patch(n, g, 'old')
                print('dipulihkan:', n)
            else:
                print('sudah asli:', n)
        if BAK.exists():
            os.replace(BAK, PACK)
            print('pack dipulihkan dari cadangan')
        else:
            print('cadangan pack tidak ada, pack tidak diubah')
        return
    load_rep()
    ents, ds, order, total, count, tsize = read_layout(PACK)
    ps = pack_state(ents)
    if 'x' in ps:
        die('entri pack bukan 3000GT asli (ukuran tidak cocok). Jalankan pulihkan dulu bila sebelumnya sudah memasang versi lain')
    pst = [patch_state(n, s, g) for n, s, g in patches]
    if ps == {'new'} and all(x == 'new' for x in pst):
        print('Sudah terpasang, tidak ada yang diubah.')
        return
    if ps != {'new'}:
        print('membangun pack baru (beberapa menit)...')
        plan = rebuild(ents, ds, order, total)
        verify(plan, ds, count, tsize)
        if not BAK.exists():
            os.replace(PACK, BAK)
        else:
            print('cadangan lama dipertahankan:', BAK.name)
        os.replace(NEW, PACK)
        print('pack terpasang, cadangan asli:', BAK.name)
    for (n, s, g), st in zip(patches, pst):
        if st == 'old':
            write_patch(n, g, 'new')
            print('ditambal:', n)
    print('SELESAI. Jalankan PPSSPP dari awal.')


main()
PYINSTALL
cat > "$S/pasang.sh" <<'SHINSTALL'
#!/bin/bash
cd "$(dirname "$0")" && python3 pasang.py "$@"
SHINSTALL
cat > "$S/buat.py" <<'PYMAKE'
#!/usr/bin/env python3
import shutil, struct, sys, zipfile
from pathlib import Path

C = Path('/storage/emulated/0/Download/CarreraGT')
OUT = C / 'out'
G = Path('/storage/emulated/0/IDM/PSP/GAME/NFSU2VIEW')
P = C / 'paket'
S = Path.home() / 'paket_src'
NAMES = ['car-3000GT-detail.n2pv', 'car-3000GT.n2pv', 'car-3000GT.n2pl', 'carsnd.n2cs', 'engine-Honda_S2000_5zigen.n2en']


def make_patch(name, dst):
    orig = G / (name + '.sebelum-carrera')
    cur = G / name
    if orig.stat().st_size != cur.stat().st_size:
        sys.exit('ukuran beda: ' + name)
    segs = []
    off = 0
    with orig.open('rb') as a, cur.open('rb') as b:
        while True:
            x = a.read(1 << 20)
            y = b.read(1 << 20)
            if not x and not y:
                break
            if x != y:
                for i, (p, q) in enumerate(zip(x, y)):
                    if p != q:
                        o = off + i
                        if segs and o <= segs[-1][1] + 64:
                            segs[-1][1] = o + 1
                        else:
                            segs.append([o, o + 1])
            off += len(x)
        out = bytearray(b'N2PT' + struct.pack('<IHI', len(segs), len(name), cur.stat().st_size) + name.encode())
        for s, e in segs:
            a.seek(s)
            b.seek(s)
            out += struct.pack('<II', s, e - s) + a.read(e - s) + b.read(e - s)
    dst.write_bytes(bytes(out))
    print('tambalan', name, '| segmen', len(segs), '|', len(out), 'B')


if P.exists():
    shutil.rmtree(P)
(P / 'data').mkdir(parents=True)
(P / 'tambal').mkdir()
for n in NAMES:
    shutil.copy(OUT / n, P / 'data' / n)
shutil.copy(C / 'skin-blank.n2sk', P / 'data' / 'skin-blank.n2sk')
if (P / 'data' / 'skin-blank.n2sk').stat().st_size != 66576:
    sys.exit('skin-blank.n2sk salah ukuran')
for n in ('parts-3000GT.n2op', 'rims.n2rm'):
    make_patch(n, P / 'tambal' / (n + '.bin'))
shutil.copy(S / 'pasang.py', P / 'pasang.py')
shutil.copy(S / 'pasang.sh', P / 'pasang.sh')
(P / 'BACA.txt').write_text(
    'Mod Carrera GT (ganti 3000GT) untuk NFSU2 PSP (OpenUG2-PSP)\n'
    'Tutup PPSSPP penuh, ekstrak zip ini, lalu di Termux:\n'
    '  bash /path/ke/CarreraGT-mod/pasang.sh\n'
    'Folder game lain: bash pasang.sh /path/folder/game\n'
    'Kembalikan: bash pasang.sh --pulihkan\n'
    'Pemasang berhenti tanpa mengubah apa pun bila berkas game tidak cocok.\n')
if (S / 'BACA.txt').exists():
    shutil.copy(S / 'BACA.txt', P / 'BACA.txt')
z = C / 'CarreraGT-mod.zip'
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(P.rglob('*')):
        if f.is_file():
            zf.write(f, 'CarreraGT-mod/' + str(f.relative_to(P)))
print('paket:', z, z.stat().st_size, 'B')
PYMAKE
python3 "$S/buat.py"
