# cari MASS semua mobil traffic di ATTRIBUTES.BIN, simpan ke catatan (hanya membaca ISO)
import io, contextlib, struct, subprocess
R = '/data/data/com.termux/files/home/NFSMW-PSP'
I = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(R + '/skrip/arsip/traffic_pola.py').read().split('nama=')[0], I)
m, h, W, P, VLT, PT, BIN = (I[k] for k in ('m', 'h', 'W', 'P', 'VLT', 'PT', 'BIN'))
NAMA = 'TRAFTAXI TRAFPIZZA TRAFHA TRAFFICCOUP TRAFSTWAG TRAF4DSEDA TRAF4DSEDB TRAF4DSEDC TRAFCOURT TRAFMINIVAN TRAFSUVA TRAFPICKUPA TRAFVANB TRAFNEWS TRAFCAMPER TRAFCEMTR TRAFDMPTR TRAFFIRE TRAFGARB TRAFAMB SEMI TRAILERA TRAILERB TRAILERCMT TRAILERCON TRAILERCRATE TRAILERLOG'.split()
KELAS = h(b'pvehicle')
KUNCI = {h(b'MASS'), h(b'mass'), h(b'Mass')}
F = lambda o: struct.unpack_from('<f', m, o)[0]
semua = {h(n.lower().encode()): n for n in NAMA + ['BMWM3GTRE46']}
rek = {}
for a in range(VLT, PT - 8, 4):
    if W(a + 4) == KELAS and W(a) in semua:
        rek.setdefault(semua[W(a)], []).append(a)

def nilai(a):
    """semua calon angka di satu rekaman: {(jenis, letak): angka}"""
    c = {}
    for o in range(a + 8, a + 0x200, 4):
        if W(o + 4) == KELAS: break
        if W(o) in KUNCI:
            c[('kunci', 0)] = F(BIN + P[o + 4][1]) if o + 4 in P and P[o + 4][0] == 1 else F(o + 4)
        if o in P and P[o][0] == 1:
            for q in range(0, 0x400, 4):
                c[('blok', o - a, q)] = F(BIN + P[o][1] + q)
    return c
data = {n: [nilai(a) for a in L] for n, L in rek.items()}
def cocok(n, k, v): return any(abs(c.get(k, -1) - v) < 0.5 for c in data.get(n, []))
calon = [k for c in data.get('TRAFTAXI', []) for k, v in c.items()
         if abs(v - 1680) < 0.5 and cocok('BMWM3GTRE46', k, 1300)]
print('rekaman pvehicle:', len(rek), 'calon letak MASS:', len(calon))
if not calon:
    print('BATAL: tidak ada letak yang cocok 1680 dan 1300; rekaman ada:', ' '.join(rek)); raise SystemExit(1)
kunci = [k for k in calon if k[0] == 'kunci']
if kunci: calon = kunci
hasil, ragu = [], 0
for n in NAMA:
    v = sorted({round(c[k]) for c in data.get(n, []) for k in calon if k in c and 100 <= c[k] <= 100000})
    if len(v) == 1: hasil.append('%s %d' % (n, v[0]))
    elif v: hasil.append('%s ragu %s' % (n, v)); ragu += 1
    else: hasil.append('%s tidak ketemu' % n)
teks = '\n'.join(hasil)
print(teks); print('letak:', calon[:4], 'ragu:', ragu)
open(R + '/skrip/arsip/traffic_berat.txt', 'w').write(teks + '\n')
s = open(R + '/CATATAN.md').read()
if '## Berat traffic dari ISO' not in s:
    open(R + '/CATATAN.md', 'a').write('\n## Berat traffic dari ISO (jangan cari ulang)\n- skrip/arsip/traffic_berat.txt; MASS pvehicle, diperiksa cocok taksi 1680 dan BMW 1300\n' + ''.join('- %s\n' % x for x in hasil))
open(R + '/skrip/arsip/berat_traffic.py', 'w').write(open(__file__).read())
def git(*a): subprocess.run(['git', '-C', R] + list(a), check=True)
git('add', 'CATATAN.md', 'skrip/arsip/traffic_berat.txt', 'skrip/arsip/berat_traffic.py')
git('commit', '-m', 'Berat mobil traffic dari ISO', '-m',
    'Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_017PN3eWyVRGN4kT6Qs7Arpe')
git('push'); print('SELESAI')
