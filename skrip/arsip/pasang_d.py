# 20 traffic versi D + ban 5 mobil. Pakai: python3 -B pasang_d.py
import os, re, sys, struct, shutil, subprocess
R = '/data/data/com.termux/files/home/NFSMW-PSP'
G = '/storage/emulated/0/Gapleknfs'
M = '/storage/emulated/0/IDM/PSP/GAME/MWVIEW'
OUT = G + '/traffic_d'
MOBIL = [('TRAFTAXI','taksi','takstex',1680), ('TRAFHA','ha','hatex',1680),
    ('TRAFPICKUPA','pickupa','pickupatex',3000), ('TRAFNEWS','news','newstex',3000)]
for n, k, kg in [('TRAFFICCOUP','coup',1680), ('TRAFSTWAG','stwag',1680), ('TRAF4DSEDA','sed_a',1680),
    ('TRAF4DSEDC','sed_c',1680), ('TRAFCOURT','court',1680), ('TRAFSUVA','suva',3000), ('TRAFVANB','vanb',3000),
    ('TRAFPIZZA','pizza',1680), ('TRAF4DSEDB','sed_b',1680), ('TRAFMINIVAN','minivan',3000),
    ('TRAFCAMPER','camper',3000), ('TRAFAMB','amb',5000), ('TRAFCEMTR','cemtr',5000),
    ('TRAFDMPTR','dmptr',5000), ('TRAFFIRE','fire',5000), ('TRAFGARB','garb',5000)]:
    MOBIL.append((n, k, k + 'tex', kg))

def git(*a): subprocess.run(['git', '-C', R] + list(a), check=True)
def ganti(s, a, b):
    if s.count(a) != 1: sys.exit('BATAL: %d x %r' % (s.count(a), a[:60]))
    return s.replace(a, b)
def sub(s, a, b):
    s, n = re.subn(a, lambda m: b, s)
    if n != 1: sys.exit('BATAL: %d x %r' % (n, a))
    return s
def segitiga(p):
    try:
        d = open(p, 'rb').read(); n = struct.unpack_from('<I', d, 8)[0]
        return sum(struct.unpack_from('<%dI' % (2 * n), d, 12)[1::2]) // 3
    except OSError: return 0
def periksa(n):
    d = open(OUT + '/traffic/' + n + '/model.bin', 'rb').read()
    t = open(OUT + '/traffic/' + n + '/tex.bin', 'rb').read()
    np_ = struct.unpack_from('<I', d, 8)[0]; nt = struct.unpack_from('<I', t, 4)[0]
    if np_ > 8 or nt > 8: return 'bagian %d tekstur %d (maks 8)' % (np_, nt)
    C = struct.unpack_from('<%dI' % (2 * np_), d, 12); o = 12 + 8 * np_; P = []
    for k in range(np_):
        nv, ni = C[2 * k], C[2 * k + 1]
        x = [struct.unpack_from('<f', d, o + 32 * i + 20)[0] for i in range(nv)]; o += 32 * nv
        I = struct.unpack_from('<%dH' % ni, d, o); o += 2 * ni
        P.append((x, I))
    T = struct.unpack_from('<%di' % np_, d, o)
    ban = [P[k] for k in range(np_) if T[k] == nt - 1]
    if len(ban) != 1: return 'bagian ban %d' % len(ban)
    x, I = ban[0]; h = len(I) // 2
    if h % 3 or not (min(x[i] for i in I[:h]) > 0 > max(x[i] for i in I[h:])): return 'urutan roda beda'

git('pull', '--ff-only')
P12, P14, F = R + '/skrip/final/12_taksi.py', R + '/skrip/final/14_traffic.py', R + '/main.c'
s12, s14, s = open(P12).read(), open(P14).read(), open(F).read()
# ban <MODEL>_TIRE tidak punya tekstur sendiri: pakai TRAFFIC_TIRE
baru12 = ganti(s12, "th=T[d9] if d9<len(T) else ''",
    "th=T[d9] if d9<len(T) else ''; th='896efc91' if th in ('57ce4c4d','ba87ad15','5499e091','5d0cdef7','1db99e8f') else th")
# semua pakai model D
baru14 = ganti(s14, '"endswith(\'_%s\' if \'TIRE\' in nm else \'_C\')"%ban', '"endswith(\'_D\')"')
try:
    open(P12, 'w').write(baru12); open(P14, 'w').write(baru14)
    subprocess.run([sys.executable, '-B', P14, OUT], env=dict(os.environ, HOME=G + '/uji_mwuji'), check=True)
    lolos = []
    for i, (n, k, tx, kg) in enumerate(MOBIL):
        why = periksa(n) if os.path.exists(OUT + '/traffic/' + n + '/model.bin') else 'tidak jadi'
        if why:
            print('LEWAT', n, why)
            if i < 4: sys.exit('BATAL: mobil lama gagal')
        else: lolos.append((n, k, tx, kg))
    s = sub(s, r'#define NMOBIL \d+', '#define NMOBIL %d' % len(lolos))
    s = sub(s, r'\{ \{ "taksi\.bin".*?\} \};', '{ %s };' % ', '.join('{ "%s.bin", "%s.bin" }' % (k, tx) for _, k, tx, _ in lolos))
    s = sub(s, r'berat\[NMOBIL\] = \{[^}]*\};', 'berat[NMOBIL] = { %s };' % ', '.join('%d.0f' % m[3] for m in lolos))
except BaseException:
    open(P12, 'w').write(s12); open(P14, 'w').write(s14); raise

lama = baru = 0
for n, k, tx, _ in lolos:
    a = segitiga(M + '/' + k + '.bin'); b = segitiga(OUT + '/traffic/' + n + '/model.bin')
    if a: lama += a; baru += b
    print(n, 'segitiga', a or '-', '->', b)
    shutil.copy(OUT + '/traffic/' + n + '/model.bin', M + '/' + k + '.bin')
    shutil.copy(OUT + '/traffic/' + n + '/tex.bin', M + '/' + tx + '.bin')
open(F, 'w').write(s)
print('TOTAL mobil lama', lama, '->', baru, '| sekarang', len(lolos), 'mobil')
os.makedirs(R + '/skrip/arsip', exist_ok=True)
shutil.copy(os.path.abspath(__file__), R + '/skrip/arsip/pasang_d.py')
git('add', 'main.c', 'skrip/final/12_taksi.py', 'skrip/final/14_traffic.py', 'skrip/arsip/pasang_d.py')
git('commit', '-m', 'Uji: traffic %d mobil versi D, ban TRAFFIC_TIRE' % len(lolos))
git('push')
print('SELESAI')
