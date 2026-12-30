# trailer kayu di belakang SEMI. Titik gandeng dan gerak ikut = buatan sendiri
import os, sys, shutil, struct, subprocess
R = '/data/data/com.termux/files/home/NFSMW-PSP'
G = '/storage/emulated/0/Gapleknfs'
M = '/storage/emulated/0/IDM/PSP/GAME/MWVIEW'
def git(*a): subprocess.run(['git', '-C', R] + list(a), check=True)
git('pull', '--ff-only')
F = R + '/main.c'; s = open(F).read()
def ganti(a, b):
    global s
    if s.count(a) != 1: sys.exit('BATAL: %d x %r' % (s.count(a), a[:60]))
    s = s.replace(a, b)

ganti('static void muat_taksi(const char *dir) {\n', r'''static Part trp[8]; static Tex trt[8]; static unsigned int trnp = 0, trnt = 0;
static float tr_jari = 0.30f, tr_kp, tr_poros, tr_x, tr_y, tr_ra, tr_lx, tr_ly; static int tr_ada = 0;
/* trailer mengikuti titik gandeng (buatan sendiri): gandar trailer tertarik di belakangnya */
static void gandeng(float x, float y, float a, float *ox, float *oy, float *oa) {
    float kx = x - sinf(a) * 2.75f * TSC, ky = y - cosf(a) * 2.75f * TSC, L = tr_kp - tr_poros;
    float dx = kx - tr_x, dy = ky - tr_y, d = sqrtf(dx * dx + dy * dy), b = a;
    if (tr_ada && d > 0.5f * L && d < 2.0f * L) b = a + fmaxf(-1.2f, fminf(1.2f, remainderf(atan2f(dx, dy) - a, 6.2831853f)));
    tr_x = kx - sinf(b) * L; tr_y = ky - cosf(b) * L; tr_ada = 1;
    *ox = kx - sinf(b) * tr_kp; *oy = ky - cosf(b) * tr_kp; *oa = b;
}
static void muat_trailer(const char *dir) {
    tk_jari = 0.30f; muat_model(dir, "trailerlog.bin", "trailerlogtex.bin");
    if (!tknp) return;
    memcpy(trp, tkp, sizeof tkp); memcpy(trt, tkt, sizeof tkt); trnp = tknp; trnt = tknt; tr_jari = tk_jari;
    float hi = -1e9f, jum = 0.0f; unsigned int n = 0;
    for (unsigned int k = 0; k < tknp; k++) for (unsigned int q = 0; q < tkp[k].nv; q++) {
        hi = fmaxf(hi, tkp[k].v[q].x);
        if (tkp[k].tex == (int)tknt - 1) { jum += tkp[k].v[q].x; n++; }
    }
    tr_kp = hi - 1.0f * TSC; tr_poros = n ? jum / n : -5.9f * TSC;
}
static void muat_taksi(const char *dir) {
    muat_trailer(dir);
''')
ganti('float maju = (8.0f + 8.0f * n) * TSC;', 'float maju = (8.0f + 8.0f * n + (tk_massa > 9000.0f ? 12.0f : 0.0f)) * TSC;')
ganti('''            const float ta = tka;
            float tx = tkx, ty = tky, tz = tkz;
''', '''            const int semi = tk_massa > 9000.0f && trnp;
            for (int g = 0; g < 1 + semi; g++) {
            float ta = tka, tx = tkx, ty = tky, tz = tkz;
            if (g) {
                gandeng(tkx, tky, tka, &tx, &ty, &ta);
                mobil_simpan(nm);
                memcpy(tkp, trp, sizeof tkp); memcpy(tkt, trt, sizeof tkt); tknp = trnp; tknt = trnt;
                tk_jari = tr_jari; tk_ra = tr_ra; tk_lx = tr_lx; tk_ly = tr_ly;
            }
''')
ganti('''            sceGuSetAllStatus(st);
            mobil_simpan(nm);
''', '''            sceGuSetAllStatus(st);
            }
            if (semi) { tr_ra = tk_ra; tr_lx = tk_lx; tr_ly = tk_ly; } else mobil_simpan(nm);
''')

B = G + '/traffic_baru'
subprocess.run([sys.executable, '-B', R + '/skrip/final/14_traffic.py', B], env=dict(os.environ, HOME=G + '/uji_mwuji'), check=True)
D = B + '/traffic/TRAILERLOG/'
d = open(D + 'model.bin', 'rb').read(); t = open(D + 'tex.bin', 'rb').read()
if struct.unpack_from('<I', d, 8)[0] > 8 or struct.unpack_from('<I', t, 4)[0] > 8: sys.exit('BATAL: trailer lebih dari 8 bagian/tekstur')
shutil.copy(D + 'model.bin', M + '/trailerlog.bin'); shutil.copy(D + 'tex.bin', M + '/trailerlogtex.bin')
open(F, 'w').write(s)
shutil.copy(os.path.abspath(__file__), R + '/skrip/arsip/pasang_gandeng.py')
git('add', 'main.c', 'skrip/arsip/pasang_gandeng.py')
git('commit', '-m', 'Uji: trailer kayu di belakang SEMI')
git('push')
print('SELESAI')
