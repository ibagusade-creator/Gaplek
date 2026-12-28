# cek_daun.py : apa yang menahan mobil di posisi SELECT terakhir? Hanya membaca.
import struct, math, re, glob
D = '/storage/emulated/0/IDM/PSP/GAME/MWVIEW/tiles/'
ISO = '/storage/emulated/0/MostWanted/NFSBLACKp.iso'
L = open(D + 'tiles.txt').read().split('\n')
h = L[0].split(); TC = [float(v) for v in h[1:4]]; S = float(h[5]); TT = float(h[7]); TX0 = int(h[9]); TY0 = int(h[11])
l = [x for x in open(D + 'log.txt', errors='ignore') if ' pos ' in x][-1].split()
i = l.index('pos'); cx, cy, a = float(l[i+1]), float(l[i+2]), float(l[i+4])
fx, fy = math.sin(a), math.cos(a)
def lokal(p):
    dx, dy = (p[0]-cx)/S, (p[1]-cy)/S
    return dx*fx + dy*fy, dx*fy - dy*fx
H = {}; tanah = set()
for ln in L[1:]:
    q = ln.split()
    if len(q) < 5: continue
    nm, tx, ty = q[0], int(q[1]), int(q[2])
    if abs(((tx+TX0+0.5)*TT-TC[0])*S-cx) > 0.8*TT*S or abs(((ty+TY0+0.5)*TT-TC[1])*S-cy) > 0.8*TT*S: continue
    f = open(D + nm, 'rb'); assert f.read(4) == b'MWCR'
    v, n = struct.unpack('<2I', f.read(8)); c = struct.unpack('<%dI' % (2*n), f.read(8*n)); P = []
    for k in range(n):
        nv, ni = c[2*k], c[2*k+1]
        P.append((f.read(24*nv), struct.unpack('<%dH' % ni, f.read(2*ni))))
    tid = struct.unpack('<%dI' % n, f.read(4*n))
    for k, (V, I) in enumerate(P):
        for j in range(0, len(I)-2, 3):
            T = [struct.unpack_from('<3f', V, 24*I[j+m]+12) for m in range(3)]
            R = [lokal(p) for p in T]
            u = [R[1][0]-R[0][0], R[1][1]-R[0][1]]; w = [R[2][0]-R[0][0], R[2][1]-R[0][1]]
            if min(r[0] for r in R) > 7 or max(r[0] for r in R) < -1 or min(r[1] for r in R) > 2.5 or max(r[1] for r in R) < -2.5: continue
            e = [(T[1][m]-T[0][m]) for m in range(3)]; g = [(T[2][m]-T[0][m]) for m in range(3)]
            nr = (e[1]*g[2]-e[2]*g[1], e[2]*g[0]-e[0]*g[2], e[0]*g[1]-e[1]*g[0]); pj = sum(x*x for x in nr)
            z = [p[2]/S for p in T]
            if pj and nr[2]**2 > 0.25*pj:
                det = u[0]*w[1]-u[1]*w[0]
                if det:
                    s = (-R[0][0]*w[1]+R[0][1]*w[0])/det; t = (-u[0]*R[0][1]+u[1]*R[0][0])/det
                    if s >= 0 and t >= 0 and s+t <= 1: tanah.add((round(z[0]+s*(z[1]-z[0])+t*(z[2]-z[0]), 1), tid[k]))
                continue
            d = max(0.0, min(r[0] for r in R))
            o = H.get(tid[k], (99, 1e9, -1e9, 0))
            H[tid[k]] = (min(o[0], d), min(o[1], min(z)), max(o[2], max(z)), o[3]+1)
top = sorted(H.items(), key=lambda t: t[1][0])[:10]
cari = {struct.pack('<I', k): k for k, _ in top}
cari.update({struct.pack('<I', k): k for _, k in tanah})
nama = {}
print('mencari nama tekstur di ISO, tunggu...')
with open(ISO, 'rb') as f:
    R = re.compile(b'|'.join(re.escape(k) for k in cari)); sisa = b''
    while cari and len(nama) < len(set(cari.values())):
        b = f.read(1 << 24)
        if not b: break
        d = sisa + b
        for m in R.finditer(d):
            s = d[max(0, m.start()-24):m.start()]
            n = s.split(b'\0')[0]
            if len(s) == 24 and re.fullmatch(rb'[A-Z0-9_\-]{3,}', n) and not s[len(n):].strip(b'\0'): nama[cari[m.group()]] = n.decode()
        sisa = d[-32:]
print('POS %.1f %.1f ARAH %.2f' % (cx, cy, a))
print('TANAH', sorted({(z, nama.get(k, '%08x' % k)) for z, k in tanah}))
for k, v in top:
    print('%08x %s jarak %.1f z %.1f..%.1f segitiga %d' % (k, nama.get(k, '?'), v[0], v[1], v[2], v[3]))
try:
    f = open(D + 'dinding.bin', 'rb'); m = f.read(4); dd = struct.unpack('<5i', f.read(20)); f.seek(4*(dd[2]*dd[3]+1), 1); K = 0.25*S; hit = []
    for x0, y0, x1, y1, z0, z1 in struct.iter_unpack('<6h', f.read(12*dd[4])):
        p = lokal((x0*K, y0*K)); q = lokal((x1*K, y1*K))
        r = [(p[0]+(q[0]-p[0])*t/40, p[1]+(q[1]-p[1])*t/40) for t in range(41)]
        r = [s for s in r if -1 <= s[0] <= 7 and abs(s[1]) <= 1.5]
        if r: hit.append((round(min(s[0] for s in r), 1), round(z0*0.25, 1), round(z1*0.25, 1)))
    print('DINDING', sorted(set(hit))[:8])
except FileNotFoundError:
    print('DINDING tidak ada')
