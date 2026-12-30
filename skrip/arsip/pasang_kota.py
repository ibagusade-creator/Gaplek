# tambah traffic beroda 4. Pakai: python3 -B pasang_kota.py
import os, sys, struct, shutil, subprocess
R = '/data/data/com.termux/files/home/NFSMW-PSP'
G = '/storage/emulated/0/Gapleknfs'
M = '/storage/emulated/0/IDM/PSP/GAME/MWVIEW'
OUT = G + '/traffic_hasil'
# (nama di ISO, nama berkas, berat kg dari ISO)
CALON = [('TRAFPIZZA','pizza',1680), ('TRAFFICCOUP','coup',1680), ('TRAFSTWAG','stwag',1680),
    ('TRAF4DSEDA','sed_a',1680), ('TRAF4DSEDB','sed_b',1680), ('TRAF4DSEDC','sed_c',1680),
    ('TRAFCOURT','court',1680), ('TRAFMINIVAN','minivan',3000), ('TRAFSUVA','suva',3000),
    ('TRAFVANB','vanb',3000), ('TRAFCAMPER','camper',3000), ('TRAFCEMTR','cemtr',5000),
    ('TRAFDMPTR','dmptr',5000), ('TRAFFIRE','fire',5000), ('TRAFGARB','garb',5000), ('TRAFAMB','amb',5000)]

def git(*a): subprocess.run(['git', '-C', R] + list(a), check=True)

def periksa(n):
    """None = lolos, selain itu alasan dilewati"""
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
    x, I = ban[0]
    xs = sorted(x[i] for i in I)
    poros = 1 + sum(1 for a, b in zip(xs, xs[1:]) if b - a > 0.45)
    if poros != 2: return 'poros roda %d (bukan 2)' % poros
    h = len(I) // 2
    if h % 3 or not (min(x[i] for i in I[:h]) > 0 > max(x[i] for i in I[h:])): return 'urutan roda beda'
    return None

git('pull', '--ff-only')
F = R + '/main.c'
s = open(F).read()
def ganti(a, b):
    global s
    if s.count(a) != 1: sys.exit('BATAL: %d x %r' % (s.count(a), a[:70]))
    s = s.replace(a, b)

subprocess.run([sys.executable, '-B', R + '/skrip/final/14_traffic.py', OUT], env=dict(os.environ, HOME=G + '/uji_mwuji'), check=True)
lolos = []
for n, k, kg in CALON:
    why = periksa(n)
    if why: print('LEWAT', n, why)
    else: print('MASUK', n); lolos.append((n, k, kg))
if not lolos: sys.exit('BATAL: tidak ada yang lolos')

lama = [('taksi.bin','takstex.bin',1680), ('ha.bin','hatex.bin',1680), ('pickupa.bin','pickupatex.bin',3000), ('news.bin','newstex.bin',3000)]
semua = lama + [(k + '.bin', k + 'tex.bin', kg) for _, k, kg in lolos]
ganti('#define NMOBIL 4', '#define NMOBIL %d' % len(semua))
ganti('{ { "taksi.bin", "takstex.bin" }, { "ha.bin", "hatex.bin" }, { "pickupa.bin", "pickupatex.bin" }, { "news.bin", "newstex.bin" } };',
      '{ %s };\n    static const float berat[NMOBIL] = { %s };' % (
      ', '.join('{ "%s", "%s" }' % (a, b) for a, b, _ in semua), ', '.join('%d.0f' % kg for _, _, kg in semua)))
ganti('tk_massa = n < 2 ? 1680.0f : 3000.0f;', 'tk_massa = berat[n];')

for n, k, _ in lolos:
    shutil.copy(OUT + '/traffic/' + n + '/model.bin', M + '/' + k + '.bin')
    shutil.copy(OUT + '/traffic/' + n + '/tex.bin', M + '/' + k + 'tex.bin')
open(F, 'w').write(s); print('main.c tertambal,', len(semua), 'mobil')
os.makedirs(R + '/skrip/arsip', exist_ok=True)
shutil.copy(os.path.abspath(__file__), R + '/skrip/arsip/pasang_kota.py')
git('add', 'main.c', 'skrip/arsip/pasang_kota.py')
git('commit', '-m', 'Uji: traffic %d mobil (beroda 4)' % len(semua))
git('push')
print('SELESAI')
