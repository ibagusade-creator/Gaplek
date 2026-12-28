# peta dari atas: apa yang menahan mobil di titik SELECT terakhir (hanya membaca)
import struct, math, zlib, os, sys
D = sys.argv[1] if len(sys.argv) > 1 else '/storage/emulated/0/IDM/PSP/GAME/MWVIEW/'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/storage/emulated/0/Download/halang.png'
T = D + 'tiles/'
cx, cy, kz, ang = map(float, open(D + 'spawn.txt').read().split())
h = open(T + 'tiles.txt').readline().split()
TCx, TCy, SC, TT, TX0, TY0 = float(h[1]), float(h[2]), float(h[5]), float(h[7]), int(h[9]), int(h[11])
zc = kz + 0.7 * SC
fx, fy, rx, ry = math.sin(ang), math.cos(ang), math.cos(ang), -math.sin(ang)
R = 12.0  # meter
W = 600
S = W / (2 * R)

def lokal(x, y):  # meter (kanan, depan) terhadap mobil
    dx, dy = (x - cx) / SC, (y - cy) / SC
    return dx * rx + dy * ry, dx * fx + dy * fy

seg = []  # (jenis, a, b, z_bawah, z_atas, ket)
def tambah(jenis, x1, y1, x2, y2, z0, z1, ket=''):
    a, b = lokal(x1, y1), lokal(x2, y2)
    if max(a[0], b[0]) < -R or min(a[0], b[0]) > R or max(a[1], b[1]) < -R or min(a[1], b[1]) > R:
        return
    seg.append((jenis, a, b, (z0 - kz) / SC, (z1 - kz) / SC, ket))

if os.path.exists(T + 'garis.bin'):
    d = open(T + 'garis.bin', 'rb').read()
    for i in range(struct.unpack_from('<I', d, 4)[0]):
        g = struct.unpack_from('<5f', d, 8 + 20 * i)
        if abs(g[4] - zc) <= 4 * SC:
            tambah('GARIS', g[0], g[1], g[2], g[3], g[4], g[4])
else:
    print('garis.bin tidak ada')

if os.path.exists(T + 'dinding.bin'):
    d = open(T + 'dinding.bin', 'rb').read()
    dd = struct.unpack_from('<5i', d, 4)
    k = 0.25 * SC
    p = 24 + 4 * (dd[2] * dd[3] + 1)
    for s in set(struct.unpack_from('<6h', d, p + 12 * i) for i in range(dd[4])):
        if s[4] * k - 0.3 * SC <= zc <= s[5] * k + 0.3 * SC:
            tambah('DINDING', s[0] * k, s[1] * k, s[2] * k, s[3] * k, s[4] * k, s[5] * k)
else:
    print('dinding.bin tidak ada')

DAUN = {0x1b73b00b, 0x520a6429, 0x6c7945ea, 0x8b8d2166, 0x8b8dadc7, 0x8b8e3a28, 0x8b8fe06f, 0xa2d37f55,
        0xc6cfe4de, 0xc874ac8f, 0xd12e028a, 0xd65417bf, 0xd7cb1758, 0xdbf97a3d}
tx0 = int(math.floor((cx / SC + TCx) / TT)) - TX0
ty0 = int(math.floor((cy / SC + TCy) / TT)) - TY0
for tx in range(tx0 - 1, tx0 + 2):
    for ty in range(ty0 - 1, ty0 + 2):
        nm = T + 't_%d_%d.bin' % (tx, ty)
        if not os.path.exists(nm):
            continue
        d = open(nm, 'rb').read()
        n = struct.unpack_from('<I', d, 8)[0]
        cnt = [struct.unpack_from('<2I', d, 12 + 8 * i) for i in range(n)]
        hs = struct.unpack_from('<%dI' % n, d, 12 + 8 * n + sum(nv * 24 + ni * 2 for nv, ni in cnt))
        p = 12 + 8 * n
        for (nv, ni), tex in zip(cnt, hs):
            V = list(struct.iter_unpack('<3I3f', d[p:p + nv * 24])); p += nv * 24
            I = struct.unpack_from('<%dH' % ni, d, p); p += ni * 2
            if tex in DAUN:
                continue
            for i in range(0, ni - 2, 3):
                P = [V[I[i + j]][3:6] for j in range(3)]
                if min(q[0] for q in P) > cx + R * 1.5 * SC or max(q[0] for q in P) < cx - R * 1.5 * SC:
                    continue
                if min(q[1] for q in P) > cy + R * 1.5 * SC or max(q[1] for q in P) < cy - R * 1.5 * SC:
                    continue
                z0, z1 = min(q[2] for q in P), max(q[2] for q in P)
                if z0 > zc + 0.3 * SC or z1 < zc - 0.3 * SC:
                    continue
                a = [P[1][j] - P[0][j] for j in range(3)]
                b = [P[2][j] - P[0][j] for j in range(3)]
                nx, ny, nz = a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]
                if nz * nz > 0.25 * (nx * nx + ny * ny + nz * nz):
                    continue
                for lv in (zc - 0.3 * SC, zc, zc + 0.3 * SC):
                    pot = []
                    for u, v in ((P[0], P[1]), (P[1], P[2]), (P[2], P[0])):
                        if (u[2] - lv) * (v[2] - lv) < 0:
                            t = (lv - u[2]) / (v[2] - u[2])
                            pot.append((u[0] + t * (v[0] - u[0]), u[1] + t * (v[1] - u[1])))
                    if len(pot) == 2:
                        tambah('MODEL', pot[0][0], pot[0][1], pot[1][0], pot[1][1], z0, z1, '%08x' % tex)

img = bytearray(b'\x20\x20\x20' * (W * W))
def titik(x, y, c, t=1):
    for j in range(-t, t + 1):
        for i in range(-t, t + 1):
            X, Y = x + i, y + j
            if 0 <= X < W and 0 <= Y < W:
                img[3 * (Y * W + X):3 * (Y * W + X) + 3] = c
def layar(a):
    return int(W / 2 + a[0] * S), int(W / 2 - a[1] * S)
def garis(a, b, c, t=1):
    (x1, y1), (x2, y2) = layar(a), layar(b)
    n = max(abs(x2 - x1), abs(y2 - y1), 1)
    for i in range(n + 1):
        titik(x1 + (x2 - x1) * i // n, y1 + (y2 - y1) * i // n, c, t)
FONT = [0o75557, 0o26227, 0o71747, 0o71717, 0o55711, 0o74717, 0o74757, 0o71111, 0o75757, 0o75717]
def angka(x, y, s, c):
    for n, ch in enumerate(s):
        g = FONT[int(ch)]
        for r in range(5):
            for k in range(3):
                if (g >> (3 * (4 - r) + 2 - k)) & 1:
                    titik(x + n * 14 + k * 3 + 1, y + r * 3 + 1, c)
for m in range(-10, 11, 2):
    garis((m, -R), (m, R), b'\x38\x38\x38', 0)
    garis((-R, m), (R, m), b'\x38\x38\x38', 0)
WARNA = {'MODEL': b'\x00\xd0\xff', 'DINDING': b'\xff\xd0\x00', 'GARIS': b'\xff\x30\x30'}
for j, a, b, z0, z1, ket in seg:
    garis(a, b, WARNA[j])
for a, b in (((-0.9, -2.3), (0.9, -2.3)), ((0.9, -2.3), (0.9, 2.3)), ((0.9, 2.3), (-0.9, 2.3)),
             ((-0.9, 2.3), (-0.9, -2.3)), ((0, 0), (0, 3.5)), ((-0.4, 2.9), (0, 3.5)), ((0.4, 2.9), (0, 3.5))):
    garis(a, b, b'\xff\xff\xff')

def dekat(a, b):
    ex, ey = b[0] - a[0], b[1] - a[1]
    L = ex * ex + ey * ey
    t = 0.0 if L == 0 else max(0.0, min(1.0, -(a[0] * ex + a[1] * ey) / L))
    p = (a[0] + t * ex, a[1] + t * ey)
    return math.hypot(*p), p
daftar, sudah = [], set()
for j, a, b, z0, z1, ket in sorted(seg, key=lambda s: dekat(s[1], s[2])[0]):
    if dekat(a, b)[1][1] < -2.0:
        continue
    d, p = dekat(a, b)
    kunci = (j, ket, round(p[0]), round(p[1] / 3))
    if kunci in sudah:
        continue
    sudah.add(kunci)
    daftar.append((j, ket, d, p, z0, z1))
    if len(daftar) == 12:
        break
print('POS %.1f %.1f' % (cx, cy))
print('biru=MODEL kuning=DINDING merah=GARIS, kotak 2 m, mobil menghadap atas')
for n, (j, ket, d, p, z0, z1) in enumerate(daftar, 1):
    print('%d %s %s jarak %.1f %s %.1f depan %.1f tinggi %.1f..%.1f' % (
        n, j, ket, d, 'kanan' if p[0] >= 0 else 'kiri', abs(p[0]), p[1], z0, z1))
    x, y = layar(p)
    titik(x, y, b'\xff\xff\xff', 3)
    angka(x + 5, y - 7, str(n), b'\xff\xff\xff')

def blok(t, b):
    return struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b))
raw = b''.join(b'\0' + bytes(img[3 * W * y:3 * W * (y + 1)]) for y in range(W))
open(OUT, 'wb').write(b'\x89PNG\r\n\x1a\n' + blok(b'IHDR', struct.pack('>2I5B', W, W, 8, 2, 0, 0, 0))
                      + blok(b'IDAT', zlib.compress(raw, 9)) + blok(b'IEND', b''))
print('PNG', OUT)
