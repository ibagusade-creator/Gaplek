#include <malloc.h>
#include <psppower.h>
#include <pspkernel.h>
#include <pspdisplay.h>
#include <pspctrl.h>
#include <pspgu.h>
#include <pspgum.h>
#include <malloc.h>
#include <stdio.h>
#include <string.h>

PSP_MODULE_INFO("MWVIEW", 0, 1, 0);
PSP_HEAP_SIZE_KB(-1024);
PSP_MAIN_THREAD_ATTR(THREAD_ATTR_USER | THREAD_ATTR_VFPU);

#define BUF_W 512
#define SCR_W 480
#define SCR_H 272

static unsigned int __attribute__((aligned(16))) list[262144];
typedef struct { float u, v, nx, ny, nz, x, y, z; } Vtx;
static float nitro_k = 0.0f; /* kekuatan nitro 0..1, halus */
typedef struct { unsigned int nv, ni; Vtx *v; unsigned short *i; int tex; } Part;
typedef struct { unsigned int w, h; unsigned int *px; } Tex;
static Part parts[32];
static Tex texs[32];
static unsigned int np = 0, nt = 0;
static int lampu[2] = { -1, -1 }; /* tekstur rem BMW: mati, nyala */

#include <math.h>
#include <stdlib.h>
#define MAXS 256
#define SPD 0.02f
typedef struct { char nm[32]; int tx, ty, lv, nt; } TEnt;
typedef struct { float u, v; unsigned int c; float x, y, z; } TVtx;
typedef struct { unsigned int a, n, g; } Lari;
typedef struct { unsigned int nv, ni; TVtx *v; unsigned short *i; unsigned int nl; Lari *l; } TPart;
typedef struct { int e; unsigned int np; TPart p[256]; unsigned int tid[256]; volatile int job; int je; } Slot;
static TEnt tle[3000];
static char tfail[3000];
static int ntle = 0, trk = 0, TX0 = 0, TY0 = 0;
static float TC[3], TSC = 0.05f, TT = 500.0f, gcx = 0, gcy = 0, gcz = 0; static float tinggi_mobil = 0;
static char tdir[256];
static float spz = 0.0f, spang = 0.0f; static int spada = 0;
static Slot sls[MAXS];

static void free_slot(Slot *s) {
    for (unsigned int k = 0; k < s->np; k++) { free(s->p[k].v); free(s->p[k].i); free(s->p[k].l); s->p[k].l = NULL; s->p[k].nl = 0; s->p[k].v = NULL; s->p[k].i = NULL; }
    s->np = 0; s->e = -1;
}
typedef struct { unsigned int h; unsigned short w, ht; unsigned int f; void *px; } CTex;
static CTex *ct;
static unsigned int nct = 0;
/* warna dunia dipertajam (saturasi 1,45) pada dua warna ujung tiap blok DXT */
static unsigned short tajam565(unsigned short c) {
    int v[3] = { ((c >> 11) & 31) * 255 / 31, ((c >> 5) & 63) * 255 / 63, (c & 31) * 255 / 31 };
    int y = (v[0] + 2 * v[1] + v[2]) / 4;
    for (int i = 0; i < 3; i++) { v[i] = y + (v[i] - y) * 29 / 20; if (v[i] < 0) v[i] = 0; if (v[i] > 255) v[i] = 255; }
    return (unsigned short)((((v[0] * 31 + 127) / 255) << 11) | (((v[1] * 63 + 127) / 255) << 5) | ((v[2] * 31 + 127) / 255));
}
static void tajamkan(unsigned char *p, unsigned int n, int dxt1) {
    unsigned int langkah = dxt1 ? 8 : 16;
    for (unsigned int o = 0; o + langkah <= n; o += langkah) {
        unsigned char *q = p + o; unsigned short c0, c1;
        memcpy(&c0, q + 4, 2); memcpy(&c1, q + 6, 2);
        unsigned short a = tajam565(c0), b = tajam565(c1);
        if (dxt1) { /* jaga urutan warna agar mode blok tidak berubah */
            if (c0 > c1) {
                if (a < b) { unsigned short t = a; a = b; b = t; for (int k = 0; k < 4; k++) q[k] ^= 0x55; }
                else if (a == b) memset(q, 0, 4);
            } else if (a > b) { unsigned short t = a; a = b; b = t; for (int k = 0; k < 4; k++) q[k] ^= (~(q[k] >> 1)) & 0x55; }
        }
        memcpy(q + 4, &a, 2); memcpy(q + 6, &b, 2);
    }
}

static void load_city(const char *dir) {
    char pth[300], mg[4];
    snprintf(pth, sizeof pth, "%stexkota.bin", dir);
    FILE *f = fopen(pth, "rb");
    if (!f) return;
    unsigned int n = 0;
    if (fread(mg, 1, 4, f) == 4 && !memcmp(mg, "MWTC", 4) && fread(&n, 4, 1, f) == 1 && n < 8000 && (ct = (CTex *)malloc(n * sizeof(CTex)))) {
        for (unsigned int k = 0; k < n; k++) {
            unsigned int h[4];
            if (fread(h, 4, 4, f) != 4) break;
            CTex *t = &ct[nct];
            t->h = h[0]; t->w = h[1] & 0xffff; t->ht = h[1] >> 16; t->f = h[2];
            t->px = memalign(16, h[3]);
            if (!t->px || fread(t->px, 1, h[3], f) != h[3]) break; tajamkan((unsigned char *)t->px, h[3], (t->f & 255) == 34);
            nct++;
        }
    }
    fclose(f);
    sceKernelDcacheWritebackAll();
}
static CTex *cari_tex(unsigned int h) {
    int a = 0, b = (int)nct - 1;
    while (h && a <= b) {
        int c = (a + b) / 2;
        if (ct[c].h == h) return &ct[c];
        if (ct[c].h < h) a = c + 1; else b = c - 1;
    }
    return NULL;
}
static volatile int gagal_mem = 0;
static void baca(void *p, unsigned int n, FILE *f) {
    static unsigned int jml = 0;
    unsigned char *d = (unsigned char *)p;
    while (n) {
        unsigned int c = n > 16384 - jml ? 16384 - jml : n;
        if (fread(d, 1, c, f) != c) return;
        d += c; n -= c; jml += c;
        if (jml >= 16384) { jml = 0; sceKernelDelayThread(4000); }
    }
}
static int load_tile(const char *path, Slot *s) {
    FILE *f = fopen(path, "rb");
    if (!f) return 0;
    char m[4]; unsigned int hd[2], cnt[512];
    if (fread(m, 1, 4, f) != 4 || memcmp(m, "MWCR", 4) != 0 || fread(hd, 4, 2, f) != 2 || hd[0] != 2 || hd[1] == 0 || hd[1] > 256) { fclose(f); return 0; }
    unsigned int n = hd[1];
    if (fread(cnt, 4, n * 2, f) != n * 2) { fclose(f); return 0; }
    for (unsigned int k = 0; k < n; k++) { s->p[k].nv = cnt[2 * k]; s->p[k].ni = cnt[2 * k + 1]; s->p[k].v = NULL; s->p[k].i = NULL; s->p[k].l = NULL; s->p[k].nl = 0; }
    s->np = n;
    for (unsigned int k = 0; k < n; k++) {
        s->p[k].v = (TVtx *)memalign(16, s->p[k].nv * sizeof(TVtx));
        s->p[k].i = (unsigned short *)memalign(16, s->p[k].ni * 2);
        if (!s->p[k].v || !s->p[k].i) { gagal_mem = 1; fclose(f); free_slot(s); return 0; }
        baca(s->p[k].v, s->p[k].nv * sizeof(TVtx), f);
        baca(s->p[k].i, s->p[k].ni * 2, f);
        sceKernelDcacheWritebackRange(s->p[k].v, s->p[k].nv * sizeof(TVtx));
        sceKernelDcacheWritebackRange(s->p[k].i, s->p[k].ni * 2);
    }
    if (fread(s->tid, 4, n, f) != n) memset(s->tid, 0, sizeof s->tid);
    else if (fread(m, 1, 4, f) == 4 && !memcmp(m, "VIS1", 4)) for (unsigned int k = 0; k < n; k++) {
        unsigned short nl = 0, g;
        if (fread(&nl, 2, 1, f) != 1 || !nl) continue;
        Lari *l = (Lari *)malloc(nl * sizeof(Lari));
        if (!l) break;
        unsigned int j;
        for (j = 0; j < nl; j++) {
            if (fread(&l[j].a, 4, 2, f) != 2 || fread(&g, 2, 1, f) != 1) break;
            l[j].g = g;
        }
        s->p[k].l = l; s->p[k].nl = j;
    }
    fclose(f);
    return 1;
}
static int track_init(const char *dir) {
    const char *c[2] = { dir, "ms0:/PSP/GAME/MWVIEW/" };
    for (int a = 0; a < 2; a++) {
        char pth[300];
        snprintf(tdir, sizeof tdir, "%stiles/", c[a]);
        snprintf(pth, sizeof pth, "%stiles.txt", tdir);
        FILE *f = fopen(pth, "r");
        if (!f) continue;
        if (fscanf(f, "C %f %f %f SC %f T %f txmin %d tymin %d", &TC[0], &TC[1], &TC[2], &TSC, &TT, &TX0, &TY0) != 7) { fclose(f); continue; }
        int best = -1, bn = -1, tx, ty, ntr, by; char nm[40];
        ntle = 0;
        while (ntle < 3000 && fscanf(f, "%31s %d %d %d %d", nm, &tx, &ty, &ntr, &by) == 5) {
            strcpy(tle[ntle].nm, nm); tle[ntle].tx = tx; tle[ntle].ty = ty; tle[ntle].lv = 0; tle[ntle].nt = ntr;
            if (ntr > bn) { bn = ntr; best = ntle; }
            ntle++;
        }
        fclose(f);
        snprintf(pth, sizeof pth, "%slod.txt", tdir);
        FILE *g = fopen(pth, "r");
        if (g) {
            char lh[64];
            if (fgets(lh, sizeof lh, g)) {
                while (ntle < 3000 && fscanf(g, "%31s %d %d %d %d", nm, &tx, &ty, &ntr, &by) == 5) {
                    strcpy(tle[ntle].nm, nm); tle[ntle].tx = tx; tle[ntle].ty = ty;
                    tle[ntle].lv = nm[0] == 'a' ? 1 : nm[0] == 'b' ? 2 : 3; tle[ntle].nt = ntr;
                    ntle++;
                }
            }
            fclose(g);
        }
        if (!ntle) continue;
        load_city(c[a]);
        for (int i = 0; i < MAXS; i++) { sls[i].e = -1; sls[i].np = 0; }
        gcx = (812.0f - TC[0]) * TSC;
        gcy = (3742.0f - TC[1]) * TSC;
        {
            char sp[300]; snprintf(sp, sizeof sp, "%.*sspawn.txt", (int)strlen(tdir) - 6, tdir);
            FILE *sf = fopen(sp, "r");
            if (sf) {
                float x, y, z, h;
                if (fscanf(sf, "%f %f %f %f", &x, &y, &z, &h) == 4) { gcx = x; gcy = y; spz = z; spang = h; spada = 1; }
                fclose(sf);
            }
        }
        return 1;
    }
    return 0;
}
static int nfail_tiles(void) { int n = 0; for (int e = 0; e < ntle; e++) n += tfail[e]; return n; }
static int hinit = 0;
// tingkat detail per cincin: 0-1 penuh (bertekstur), 2 = a, 3-4 = b, 5-6 = c
static unsigned int st_draw, st_tri, a_muat, a_gambar, a_gpu, st_n, a_cpu, a_lain, u0;
static unsigned int a_trf, a_sns, a_rn, tk0, a_gbr, a_rda, g0, a_tnh, sudah_tanah;
static unsigned int c_maks, a_mbl, a_efk, a_hud, p_u, a_jatah, a_belum;
static unsigned int f_muat, f_gambar, f_gpu, telat, mdt, mm, mg, mp, mi;
static const int LR[7] = { 0, 0, 1, 2, 2, 3, 3 };
static SceUID lsema = -1;
static int loader_thread(SceSize args, void *argp) {
    for (;;) {
        sceKernelWaitSema(lsema, 1, NULL);
        for (int s = 0; s < MAXS; s++) if (sls[s].job == 1) {
            char pth[300]; snprintf(pth, sizeof pth, "%s%s", tdir, tle[sls[s].je].nm);
            gagal_mem = 0;
            int hasil = load_tile(pth, &sls[s]);
            if (!hasil) {
                char lp[300]; snprintf(lp, sizeof lp, "%slog.txt", tdir);
                FILE *lf = fopen(lp, "a");
                if (lf) { fprintf(lf, "GAGAL %s mem %d pakai %d\n", tle[sls[s].je].nm, gagal_mem, (int)mallinfo().uordblks); fclose(lf); }
            }
            sls[s].job = hasil ? 2 : 3;
            break;
        }
    }
    return 0;
}
static void update_tiles(float cx, float cy, float *cz, float *ang) {
    static const int LW[4] = { 1, 3, 7, 20 };
    int ctx = (int)floorf((cx / TSC + TC[0]) / TT) - TX0;
    int cty = (int)floorf((cy / TSC + TC[1]) / TT) - TY0;
    if (lsema < 0) {
        lsema = sceKernelCreateSema("muat", 0, 0, MAXS, NULL);
        SceUID th = sceKernelCreateThread("muat", loader_thread, 0x30, 0x8000, PSP_THREAD_ATTR_USER, NULL);
        if (th >= 0) sceKernelStartThread(th, 0, NULL);
    }
    static int lx, ly, diam = 0;
    if (diam && hinit && ctx == lx && cty == ly) return;
    for (int s = 0; s < MAXS; s++) {
        if (sls[s].job == 2) { sls[s].e = sls[s].je; sls[s].job = 0; }
        else if (sls[s].job == 3) { tfail[sls[s].je] = 1; sls[s].job = 0; }
    }
    for (int s = 0; s < MAXS; s++) if (sls[s].e >= 0) {
        TEnt *t = &tle[sls[s].e];
        int dx = abs(t->tx - ctx), dy = abs(t->ty - cty), r = dx > dy ? dx : dy;
        int buang = r > 6;
        if (!buang && t->lv != LR[r] && t->lv != 3)
            for (int q = 0; q < MAXS; q++) if (sls[q].e >= 0) {
                TEnt *u = &tle[sls[q].e];
                if (u->tx == t->tx && u->ty == t->ty && u->lv == LR[r]) { buang = 1; break; }
            }
        if (buang) free_slot(&sls[s]);
    }
    int fly = 0, pend = 0;
    for (int s = 0; s < MAXS; s++) if (sls[s].job) fly++;
    for (int ps = 0; ps < 8; ps++) for (int e = 0; e < ntle; e++) {
        TEnt *t = &tle[e];
        int dx = abs(t->tx - ctx), dy = abs(t->ty - cty), r = dx > dy ? dx : dy;
        if (tfail[e] || r > 6) continue;
        if (ps == 0 ? t->lv != 3 : (r != ps - 1 || t->lv == 3 || t->lv != LR[r])) continue;
        int have = 0, fr = -1;
        for (int s = 0; s < MAXS; s++) {
            if (sls[s].e == e) have = 1;
            if (sls[s].job && sls[s].je == e) { have = 1; if (r <= 1) pend++; }
            if (sls[s].e < 0 && !sls[s].job && fr < 0) fr = s;
        }
        if (have) continue;
        if (r <= 1) pend++;
        if (fr < 0 || fly >= 2) continue;
        sls[fr].je = e; sls[fr].job = 1; fly++;
        sceKernelSignalSema(lsema, 1);
    }
    diam = (fly == 0); lx = ctx; ly = cty;
    if (hinit && pend) a_belum++;
    if (!hinit && pend == 0) {
        float bd = 1e30f, bz = 0; int found = 0;
        for (int s = 0; s < MAXS; s++) if (sls[s].e >= 0) for (unsigned int k = 0; k < sls[s].np; k++) {
            TPart *p = &sls[s].p[k];
            for (unsigned int q = 0; q < p->nv; q++) {
                float dx = p->v[q].x - cx, dy = p->v[q].y - cy, d = dx * dx + dy * dy;
                if (d < bd) { bd = d; bz = p->v[q].z; found = 1; }
            }
        }
        if (found) {
            *cz = bz + 0.15f; hinit = 1;
            int bins[16] = {0};
            float rr = 2.0f * TT * TSC;
            for (int s2 = 0; s2 < MAXS; s2++) if (sls[s2].e >= 0) {
                int w = LW[tle[sls[s2].e].lv];
                for (unsigned int k = 0; k < sls[s2].np; k++)
                    for (unsigned int q = 0; q < sls[s2].p[k].nv; q++) {
                        float dx = sls[s2].p[k].v[q].x - cx, dy = sls[s2].p[k].v[q].y - cy, d2 = dx * dx + dy * dy;
                        if (d2 < 1.0f || d2 > rr * rr) continue;
                        int b = (int)floorf((atan2f(dx, dy) + GU_PI) / (GU_PI / 8.0f));
                        bins[(b % 16 + 16) % 16] += w;
                    }
            }
            int bb = 0, bs = -1;
            for (int b = 0; b < 16; b++) { int t = bins[(b + 15) % 16] + bins[b] + bins[(b + 1) % 16]; if (t > bs) { bs = t; bb = b; } }
            *ang = -GU_PI + (bb + 0.5f) * (GU_PI / 8.0f);
        }
    }
}
static int slot_tri(const Slot *s) {
    int n = 0;
    for (unsigned int k = 0; k < s->np; k++) n += s->p[k].ni / 3;
    return n;
}
extern unsigned char msx[];
static unsigned char huruf(int c, int r) {
    static const char *K = "0123456789.-ABCDFGHIMOPRSTUW";
    static const unsigned short G[28] = { 075557, 026227, 071747, 071717, 055711, 074717, 074757, 071111, 075757, 075717, 000002, 000700,
        025755, 065656, 034443, 065556, 074644, 034553, 055755, 072227, 057755, 025552, 065644, 065655, 034216, 072222, 055557, 055775 };
    if (c >= 'a' && c <= 'z') c -= 32;
    const char *k = c ? strchr(K, c) : 0;
    return k && r < 5 ? (unsigned char)(((G[k - K] >> (3 * (4 - r))) & 7) << 5) : 0;
}
/* percikan kuning saat sudut kiri/kanan mobil kena */
static int percik_sisa[2] = { 0, 0 };
static void percik(float px, float py, float pz, float ang) {
    static float t = 0.0f;
    if (percik_sisa[0] <= 0 && percik_sisa[1] <= 0) return;
    t += 1.0f / 30.0f;
    typedef struct { unsigned int c; float x, y, z; } SV;
    enum { N = 104 };
    int st = sceGuGetAllStatus();
    sceGumMatrixMode(GU_MODEL); sceGumPushMatrix(); sceGumLoadIdentity();
    ScePspFVector3 pos = { px, py, pz };
    sceGumTranslate(&pos); sceGumRotateZ(GU_PI / 2.0f - ang);
    sceGuDisable(GU_TEXTURE_2D); sceGuDisable(GU_LIGHTING); sceGuDisable(GU_ALPHA_TEST); sceGuDisable(GU_CULL_FACE); sceGuDisable(GU_FOG);
    sceGuEnable(GU_DEPTH_TEST); sceGuEnable(GU_CLIP_PLANES); sceGuEnable(GU_BLEND);
    sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0); sceGuDepthMask(GU_TRUE);
    for (int k = 0; k < 2; k++) {
        if (percik_sisa[k] <= 0) continue;
        percik_sisa[k]--;
        float sisi = k == 0 ? 1.0f : -1.0f; /* lokal +y = kiri */
        SV *v = (SV *)sceGuGetMemory(N * 6 * sizeof(SV)), *o = v;
        for (int i = 0; i < N; i++) {
            unsigned int h = (unsigned int)(i + 1 + 200 * k) * 2654435761u;
            float w = t * 1.8f + (float)((h >> 9) % 100) / 100.0f;
            unsigned int ke = (unsigned int)w;
            float f = w - (float)ke, d = f * 0.55f;
            unsigned int r = (h ^ (ke * 2246822519u)) * 3266489917u;
            float x = 1.5f - (6.0f + (float)((r >> 4) % 110) / 10.0f) * d;
            float y = sisi * (1.0f + (0.8f + (float)((r >> 12) % 42) / 10.0f) * d);
            float z = 0.45f + (0.8f + (float)((r >> 20) % 30) / 10.0f) * d - 5.0f * d * d;
            float u = (((r >> 26) & 1) ? 0.042f : 0.028f) * (1.0f - 0.4f * f);
            unsigned int c = ((unsigned int)(210.0f * (1.0f - f)) << 24) | (f < 0.25f ? 0x88C0D0 : f < 0.65f ? 0x4890B8 : 0x306080);
            if (z < 0.04f) z = 0.04f;
            x *= TSC; y *= TSC; z *= TSC; u *= TSC;
            SV a = { c, x, y - u, z }, b = { c, x, y, z + u }, e = { c, x, y + u, z }, g = { c, x, y, z - u };
            *o++ = a; *o++ = b; *o++ = e; *o++ = a; *o++ = e; *o++ = g;
        }
        sceGumDrawArray(GU_TRIANGLES, GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_3D, o - v, 0, v);
    }
    sceGumPopMatrix(); sceGumUpdateMatrix();
    sceGuDepthMask(GU_FALSE); sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0);
    sceGuSetAllStatus(st);
}
/* blur kecepatan: pinggir layar ditarik memanjang dari titik lenyap, mobil tetap tajam */
#include <pspge.h>
static void kabur(float laju, float ni) {
    float kmh = fabsf(laju) * 3.6f;
    if (kmh <= 180.0f && ni <= 0.0f) return;
    float t = fminf(1.0f, fmaxf(0.0f, (kmh - 180.0f) / 200.0f));
    float masuk = fmaxf(ni, sqrtf(t)), s = 0.2f + 0.4f * t;
    s += (1.0f - s) * ni;
    void *tampil = 0; int lebar = 0, fmt = 0;
    sceDisplayGetFrameBuf(&tampil, &lebar, &fmt, 1);
    if (!tampil || lebar != BUF_W || fmt != 3) return;
    unsigned int geser = ((unsigned int)tampil & 0x1FFFFF) ? 0 : BUF_W * 272 * 4;
    void *kini = (char *)sceGeEdramGetAddr() + geser;
    typedef struct { float u, v; unsigned int c; float x, y, z; } KV;
    enum { NX = 16, NY = 10 };
    int st = sceGuGetAllStatus();
    sceGuDisable(GU_DEPTH_TEST); sceGuDisable(GU_LIGHTING); sceGuDisable(GU_ALPHA_TEST); sceGuDisable(GU_CULL_FACE); sceGuDisable(GU_FOG);
    sceGuEnable(GU_TEXTURE_2D); sceGuEnable(GU_BLEND);
    sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0);
    sceGuTexMode(GU_PSM_8888, 0, 0, 0); sceGuTexFunc(GU_TFX_MODULATE, GU_TCC_RGB);
    sceGuTexFilter(GU_LINEAR, GU_LINEAR); sceGuTexWrap(GU_CLAMP, GU_CLAMP);
    sceGuTexScale(1.0f, 1.0f); sceGuTexOffset(0.0f, 0.0f);
    for (int p = 0; p < 5; p++) {
        float zoom = 1.0f + (0.006f + 0.020f * s) * masuk * (1.0f + 0.35f * p);
        KV *v = (KV *)sceGuGetMemory(NX * NY * 6 * sizeof(KV)), *o = v;
        for (int j = 0; j < NY; j++) for (int i = 0; i < NX; i++) {
            static const int U[6][2] = { {0,0}, {1,0}, {1,1}, {0,0}, {1,1}, {0,1} };
            for (int n = 0; n < 6; n++) {
                float x = 480.0f * (i + U[n][0]) / NX, y = 272.0f * (j + U[n][1]) / NY;
                float dx = (x - 240.0f) / (155.0f - fmaxf(30.0f * ni, 40.0f * t)), dy = (y - 160.0f) / (y < 160.0f ? 120.0f - fmaxf(50.0f * ni, 35.0f * t) : 120.0f - 25.0f * t);
                float w = fminf(1.0f, fmaxf(0.0f, (sqrtf(dx * dx + dy * dy) - 1.0f) / 0.8f));
                unsigned int a = (unsigned int)(w * masuk * 140.0f);
                *o++ = (KV){ 240.0f + (x - 240.0f) / zoom, 115.0f + (y - 115.0f) / zoom, (a << 24) | 0xffffff, x, y, 0.0f };
            }
        }
        sceGuTexImage(0, 512, 512, BUF_W, kini); sceGuTexFlush(); sceGuTexSync();
        sceGuDrawArray(GU_TRIANGLES, GU_TEXTURE_32BITF | GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_2D, o - v, 0, v);
    }
    sceGuTexWrap(GU_REPEAT, GU_REPEAT);
    sceGuSetAllStatus(st);
}
static void cerah(void) {
    typedef struct { unsigned int c; short x, y, z; } CV;
    CV *v = (CV *)sceGuGetMemory(2 * sizeof(CV));
    v[0] = (CV){ 0xFF608090, 0, 0, 1 }; v[1] = (CV){ 0xFF608090, 480, 272, 1 };
    int st = sceGuGetAllStatus();
    sceGuDisable(GU_TEXTURE_2D); sceGuDisable(GU_ALPHA_TEST); sceGuDisable(GU_LIGHTING); sceGuDisable(GU_FOG); sceGuDisable(GU_CULL_FACE);
    sceGuEnable(GU_DEPTH_TEST); sceGuEnable(GU_BLEND);
    sceGuDepthFunc(GU_LESS); sceGuDepthMask(GU_TRUE);
    sceGuBlendFunc(GU_ADD, 0, GU_FIX, 0, 0xffffff);
    sceGuDrawArray(GU_SPRITES, GU_COLOR_8888 | GU_VERTEX_16BIT | GU_TRANSFORM_2D, 2, 0, v);
    sceGuDepthFunc(GU_GEQUAL); sceGuDepthMask(GU_FALSE);
    sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0);
    sceGuSetAllStatus(st);
}
#include <pspdisplay.h>
static float hujan_deras;
static void hujan_roda(float x, float y, float z, float ang, float laju, float sk) {
    typedef struct { unsigned int c; float x, y, z; } PV;
    static unsigned int f = 0; f++;
    float kmh = fabsf(laju) * 3.6f;
    if (hujan_deras <= 0.4f || kmh <= 10.0f) return;
    float kuat = fminf(1.0f, (hujan_deras - 0.4f) / 0.4f) * fminf(1.0f, (kmh - 10.0f) / 100.0f);
    float dx = sinf(ang), dy = cosf(ang), rx = dy, ry = -dx, arah = laju < 0.0f ? -1.0f : 1.0f;
    int st = sceGuGetAllStatus();
    sceGuDisable(GU_TEXTURE_2D); sceGuDisable(GU_LIGHTING); sceGuDisable(GU_ALPHA_TEST);
    sceGuDisable(GU_CULL_FACE); sceGuDisable(GU_FOG);
    sceGuEnable(GU_DEPTH_TEST); sceGuEnable(GU_BLEND); sceGuDepthMask(GU_TRUE);
    sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0);
    sceGumPushMatrix(); sceGumLoadIdentity();
    sceGuShadeModel(GU_SMOOTH);
    PV *v = (PV *)sceGuGetMemory(60 * 24 * sizeof(PV));
    for (int i = 0; i < 60; i++) {
        unsigned int h = (unsigned int)(i + 1) * 2654435761u;
        float a = fmodf(f * (0.06f + ((h >> 4) % 100) * 0.0004f) + (h % 1000) / 1000.0f, 1.0f);
        float p1 = ((h >> 10) % 100) / 100.0f, p2 = ((h >> 20) % 100) / 50.0f - 1.0f;
        float sisi = (i & 1) ? 1.0f : -1.0f;
        float mundur = 1.5f + a * (0.6f + 1.8f * kuat) * arah;
        float samping = sisi * (0.75f + 0.1f * a) + p2 * (0.07f + 0.18f * a);
        float tinggi = 0.15f + sinf(a * GU_PI) * (0.1f + 0.3f * p1) * (0.4f + 0.6f * kuat);
        float px = x + (rx * samping - dx * mundur) * sk, py = y + (ry * samping - dy * mundur) * sk, pz = z + tinggi * sk;
        float q = (0.05f + 0.15f * a) * sk;
        unsigned int c = ((unsigned int)(80.0f * kuat * (1.0f - a)) << 24) | 0xE0D6CD;
        PV tengah = { c, px, py, pz };
        for (int k = 0; k < 8; k++) {
            float t0 = k * (GU_PI / 4.0f), t1 = (k + 1) * (GU_PI / 4.0f);
            v[i * 24 + k * 3] = tengah;
            v[i * 24 + k * 3 + 1] = (PV){ 0x00E0D6CD, px + rx * cosf(t0) * q, py + ry * cosf(t0) * q, pz + sinf(t0) * q };
            v[i * 24 + k * 3 + 2] = (PV){ 0x00E0D6CD, px + rx * cosf(t1) * q, py + ry * cosf(t1) * q, pz + sinf(t1) * q };
        }
    }
    sceGumDrawArray(GU_TRIANGLES, GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_3D, 60 * 24, 0, v);
    sceGumPopMatrix();
    sceGuDepthMask(GU_FALSE);
    sceGuSetAllStatus(st);
}
/* hujan: mendung, gerimis, lebat; butiran di lensa; SEGITIGA */
static float hujan_deras = 0.0f, hujan_mendung = 0.0f, hujan_teduh = 0.0f;
static unsigned int hujan_benih = 12345u;
static float hujan_acak(void) { hujan_benih = hujan_benih * 1664525u + 1013904223u; return (hujan_benih >> 16) / 65536.0f; }
static void hujan(unsigned int tombol, float laju) {
    static int nyala = 0, tekan = 0, w = 0; static unsigned int f = 0; 
    int kini = 0; (void)tombol; /* tombol hujan dilepas */
    if (kini && !tekan) nyala = !nyala;
    tekan = kini; (void)laju;
    if (nyala) {
        hujan_mendung = fminf(1.0f, hujan_mendung + 1.0f / 300.0f);
        if (hujan_mendung >= 1.0f) {
            if (w < 90) w++;
            float m = w < 30 ? 0.25f * w / 30.0f : 0.25f + 0.75f * (w - 30) / 60.0f;
            hujan_deras += fmaxf(-1.0f / 150.0f, fminf(1.0f / 60.0f, m - hujan_deras));
        }
    } else {
        w = 0;
        if (hujan_deras > 0.0f) hujan_deras = fmaxf(0.0f, hujan_deras - 1.0f / 150.0f);
        else hujan_mendung = fmaxf(0.0f, hujan_mendung - 1.0f / 300.0f);
    }
    if (hujan_mendung <= 0.0f) return;
    typedef struct { unsigned int c; short x, y, z; } RV;
    f++;
    int st = sceGuGetAllStatus();
    sceGuDisable(GU_TEXTURE_2D); sceGuDisable(GU_DEPTH_TEST); sceGuDisable(GU_LIGHTING);
    sceGuDisable(GU_ALPHA_TEST); sceGuDisable(GU_CULL_FACE); sceGuDisable(GU_FOG);
    sceGuEnable(GU_BLEND); sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0);
    RV *g = (RV *)sceGuGetMemory(2 * sizeof(RV));
    unsigned int c = ((unsigned int)(104.0f * hujan_mendung) << 24) | 0x302018;
    g[0] = (RV){ c, 0, 0, 0 }; g[1] = (RV){ c, 480, 272, 0 };
    sceGuDrawArray(GU_SPRITES, GU_COLOR_8888 | GU_VERTEX_16BIT | GU_TRANSFORM_2D, 2, 0, g);
    typedef struct { float x, y, r, u, a, tunda, v, jx[6], jy[6]; int nj; } TT; /* air kaca: hantam kaca lalu meluncur */
    typedef struct { unsigned int c; float x, y, z; } FV;
    typedef struct { float u, v; unsigned int c; float x, y, z; } VT;
    static TT d[200]; static int siap = 0;
    float vk = fminf(1.0f, fabsf(laju) * 3.6f / 150.0f);
    int n = (int)(70.0f * hujan_deras * (1.0f - hujan_teduh) + 0.5f);
    void *layar = 0; int lebar = 0, format = 0;
    sceDisplayGetFrameBuf(&layar, &lebar, &format, 0);
    if (layar) {
        sceGuTexFlush();
        sceGuTexMode(format, 0, 0, 0);
        sceGuTexImage(0, 512, 512, lebar, layar);
        sceGuTexFunc(GU_TFX_MODULATE, GU_TCC_RGB);
    }
    sceGuShadeModel(GU_SMOOTH);
    for (int i = 0; i < 200; i++) {
        TT *p = &d[i];
        int baru = !siap;
        if (siap) {
            p->a += 1.0f / 30.0f;
            if (p->a > p->tunda) {
                if (vk < 0.05f) {
                    p->v = fminf(8.0f, p->v + (p->r > 2.3f ? 0.35f : 0.18f));
                    if (hujan_acak() < 0.08f) p->v *= 0.25f;
                    p->y += p->v; p->x += hujan_acak() * 0.5f - 0.25f;
                } else {
                    p->v = fminf(18.0f, p->v + 1.2f * vk + 0.3f);
                    float ax = p->x - 240.0f, ay = p->y - 136.0f, j = sqrtf(ax * ax + ay * ay);
                    if (j < 1.0f) j = 1.0f;
                    p->x += ax / j * p->v; p->y += ay / j * p->v;
                }
                if (p->nj == 6) { for (int k = 0; k < 5; k++) { p->jx[k] = p->jx[k + 1]; p->jy[k] = p->jy[k + 1]; } p->nj = 5; }
                p->jx[p->nj] = p->x; p->jy[p->nj] = p->y; p->nj++;
            }
            if (p->a > p->u || p->x < -9.0f || p->x > 489.0f || p->y < -9.0f || p->y > 281.0f) baru = 1;
        }
        if (baru) {
            p->x = hujan_acak() * 480.0f; p->y = hujan_acak() * 250.0f;
            if (siap && vk >= 0.05f) {
                float t = hujan_acak() * 6.2832f, j = 60.0f + hujan_acak() * 200.0f;
                p->x = 240.0f + cosf(t) * j; p->y = 136.0f + sinf(t) * j * 0.65f;
            }
            p->r = hujan_acak() < 0.9f ? 0.9f + hujan_acak() * 1.1f : 2.4f + hujan_acak();
            p->tunda = 0.05f + hujan_acak() * 0.25f;
            p->u = 0.8f + hujan_acak() * 1.2f;
            p->a = siap ? 0.0f : hujan_acak() * 2.0f;
            p->v = 0.0f; p->nj = 0;
        }
        if (i >= n) continue;
        float r = p->r * (1.0f - 0.55f * vk);
        if (p->nj > 1) {
            FV *q = (FV *)sceGuGetMemory(p->nj * 2 * sizeof(FV));
            for (int k = 0; k < p->nj; k++) {
                int k0 = k ? k - 1 : 0, k1 = k ? k : 1;
                float ax = p->jx[k1] - p->jx[k0], ay = p->jy[k1] - p->jy[k0], j = sqrtf(ax * ax + ay * ay);
                if (j < 0.01f) { ax = 0.0f; ay = 1.0f; j = 1.0f; }
                float sx = -ay / j * r * 0.4f, sy = ax / j * r * 0.4f;
                unsigned int cj = ((unsigned int)(41.0f * (k + 1) / p->nj) << 24) | 0xF8ECE1;
                q[2 * k] = (FV){ cj, p->jx[k] + sx, p->jy[k] + sy, 0.0f };
                q[2 * k + 1] = (FV){ cj, p->jx[k] - sx, p->jy[k] - sy, 0.0f };
            }
            sceGuDrawArray(GU_TRIANGLE_STRIP, GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_2D, p->nj * 2, 0, q);
        }
        if (p->a < 0.12f) {
            float rc = r * (1.0f + p->a * 14.0f);
            unsigned int cc = ((unsigned int)(102.0f * (1.0f - p->a / 0.12f)) << 24) | 0xFAF2EB;
            FV *q = (FV *)sceGuGetMemory(11 * sizeof(FV));
            for (int k = 0; k <= 10; k++) {
                float t = k * (GU_PI / 5.0f);
                q[k] = (FV){ cc, p->x + cosf(t) * rc, p->y + sinf(t) * rc, 0.0f };
            }
            sceGuDrawArray(GU_LINE_STRIP, GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_2D, 11, 0, q);
        }
        float ux = 0.0f, uy = 1.0f;
        if (vk >= 0.05f) {
            float ax = p->x - 240.0f, ay = p->y - 136.0f, j = sqrtf(ax * ax + ay * ay);
            if (j > 1.0f) { ux = ax / j; uy = ay / j; }
        }
        float rp = r * (1.0f + fminf(0.6f, p->v * 0.06f));
        VT *v = (VT *)sceGuGetMemory(10 * sizeof(VT));
        v[0] = (VT){ p->x, p->y, 0xFFFFFFFF, p->x, p->y, 0.0f };
        for (int j = 0; j <= 8; j++) {
            float t = j * (GU_PI / 4.0f), c = cosf(t) * rp, w = sinf(t) * r;
            float ox = ux * c - uy * w, oy = uy * c + ux * w;
            float tu = fmaxf(0.0f, fminf(479.0f, p->x - ox * 3.0f));
            float tv = fmaxf(0.0f, fminf(271.0f, p->y - oy * 3.0f));
            v[1 + j] = (VT){ tu, tv, 0xFFFFFFFF, p->x + ox, p->y + oy, 0.0f };
        }
        if (layar) {
            sceGuEnable(GU_TEXTURE_2D);
            sceGuDrawArray(GU_TRIANGLE_FAN, GU_TEXTURE_32BITF | GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_2D, 10, 0, v);
            sceGuDisable(GU_TEXTURE_2D);
        }
        FV *g2 = (FV *)sceGuGetMemory(6 * sizeof(FV));
        for (int k = 0; k < 6; k++) {
            float t = 0.3f + k * 0.51f;
            g2[k] = (FV){ 0x4D201610, p->x + cosf(t) * r, p->y + r * 0.15f + sinf(t) * r, 0.0f };
        }
        sceGuDrawArray(GU_LINE_STRIP, GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_2D, 6, 0, g2);
        FV *k2 = (FV *)sceGuGetMemory(2 * sizeof(FV));
        float hx = p->x - r * 0.4f, hy = p->y - r * 0.55f;
        k2[0] = (FV){ 0xA6FFFFFF, hx, hy, 0.0f }; k2[1] = (FV){ 0xA6FFFFFF, hx + r * 0.35f + 0.5f, hy + 1.0f, 0.0f };
        sceGuDrawArray(GU_SPRITES, GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_2D, 2, 0, k2);
    }
    sceGuTexFunc(GU_TFX_MODULATE, GU_TCC_RGBA);
    siap = 1;
    sceGuSetAllStatus(st);
}
typedef struct { unsigned int c; short x, y, z; } HudV;
static unsigned char __attribute__((aligned(16))) hpx[5][16384];
typedef struct { float u, v; unsigned int c; float x, y, z; } HT;
static void hgambar(int n, int w, int h, const float q[4][2]) {
    HT *v = (HT *)sceGuGetMemory(4 * sizeof(HT));
    for (int i = 0; i < 4; i++) v[i] = (HT){ (i & 1) ? (float)w : 0.0f, (i & 2) ? (float)h : 0.0f, 0xffffffff, q[i][0], q[i][1], 0.0f };
    sceGuTexImage(0, w, h, w, hpx[n]); sceGuTexFlush();
    sceGuDrawArray(GU_TRIANGLE_STRIP, GU_TEXTURE_32BITF | GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_2D, 4, 0, v);
}
static float selip_k = 0.0f, ban_bx = -1.35f, ban_by = 0.75f, ban_dx = 1.35f; /* meter */
static float angguk = 0.0f, oleng = 0.0f; static int kena_pagar = 0; /* badan mobil saat loncat */
static int gg = 0; static int getar_n = 0; static float getar_a = 0.0f; /* getar kamera saat tabrak lurus */
static float dorong(float v) {
    static const float T[9] = { 170, 251, 340, 428, 467, 452, 411, 375, 350 };
    static const float G[6] = { 4.1f, 2.53f, 1.67f, 1.23f, 1.0f, 0.83f };
    static int lama = 0;
    static float tunda = 0.0f, spool = 0.0f;
    const float dt = 1.0f / 30.0f, R = 0.3433f, M = 1300.0f;
    if (v < 1.0f) { gg = 0; lama = 0; tunda = 0.0f; }
    if (gg != lama) { tunda = 0.25f * G[gg]; lama = gg; }
    float rpm = fmaxf(800.0f, fminf(8500.0f, v * 60.0f / (2.0f * 3.14159265f * R) * 3.4f * G[gg]));
    if (rpm >= 2340.0f && tunda <= 0.0f) spool = fminf(1.0f, spool + dt / 2.0f);
    else spool = fmaxf(0.0f, spool - dt / 0.25f);
    float x = (rpm - 800.0f) / 1087.5f;
    int i = (int)x, j = i < 8 ? i + 1 : 8;
    float torsi = (T[i] + (T[j] - T[i]) * (x - i)) * 1.3558f;
    float boost = rpm >= 2340.0f ? 0.2f : -0.05f * (rpm - 800.0f) / 1540.0f;
    float konv = 1.0f + 0.3f * (1.0f - fminf(1.0f, (rpm - 800.0f) / 4350.0f));
    float F = torsi * (1.0f + boost * spool) * G[gg] * 3.4f * konv / R;
    if (tunda > 0.0f) { tunda -= dt; F = 0.0f; }
    F = fminf(F, M * 9.81f); /* batas ban 1 g: buatan sendiri */
    return (F - 0.32f * v * v) / M;
}
/* HUD free roam dari ISO: hud2.bin (skrip/final/20_hud.py) */
typedef struct { int tex, peran, param; float x, y, w, h, m[4]; unsigned int c; } H2E;
static int hud2(float laju) {
    static int ok = -1, nt = 0, ne = 0, tw[32], th[32];
    static void *px[32];
    static H2E el[64];
    if (ok < 0) {
        ok = 0;
        FILE *f = fopen("hud2.bin", "rb");
        if (f) {
            char id[4];
            if (fread(id, 1, 4, f) == 4 && !memcmp(id, "MWHD", 4) && fread(&nt, 4, 1, f) == 1 && nt > 0 && nt <= 32) {
                int i = 0;
                for (; i < nt; i++) {
                    unsigned int wh[2];
                    if (fread(wh, 4, 2, f) != 2 || wh[0] > 256 || wh[1] > 256) break;
                    size_t n = wh[0] * wh[1] * 4;
                    tw[i] = wh[0]; th[i] = wh[1];
                    if (!(px[i] = memalign(16, n)) || fread(px[i], 1, n, f) != n) break;
                }
                ok = i == nt && fread(&ne, 4, 1, f) == 1 && ne > 0 && ne <= 64 && fread(el, sizeof(H2E), ne, f) == (size_t)ne;
            }
            fclose(f);
            sceKernelDcacheWritebackAll();
        }
    }
    if (!ok) return 0;

    /* putaran mesin: rumus sama dengan speedo() */
    static const float rasio[6] = { 4.1f, 2.53f, 1.67f, 1.23f, 1.0f, 0.83f };
    const float kali = 60.0f / (2.0f * 3.14159265f * 0.3433f) * 3.4f;
    float lj = fabsf(laju), kmh = lj * 3.6f;
    int mdr = laju < -0.3f;
    if (mdr) gg = 0;
    else {
        while (gg < 5 && lj * kali * rasio[gg] > 8400.0f) gg++;
        while (gg > 0 && lj * kali * rasio[gg] < 8400.0f * rasio[gg] / rasio[gg - 1] - 200.0f) gg--;
    }
    float rpm = fmaxf(800.0f, fminf(9500.0f, lj * kali * (mdr ? 3.2f : rasio[gg])));
    rpm += selip_k * fmaxf(0.0f, 7800.0f - rpm);
    static float lalu = 0.0f, g = 0.0f;
    float mau = fmaxf(-1.0f, fminf(1.0f, (kmh - lalu) * 1.2f));
    lalu = kmh; g += (mau - g) * 0.1f;

    int st = sceGuGetAllStatus();
    sceGuDisable(GU_DEPTH_TEST); sceGuDisable(GU_LIGHTING); sceGuDisable(GU_ALPHA_TEST); sceGuDisable(GU_STENCIL_TEST);
    sceGuDisable(GU_CULL_FACE); sceGuDisable(GU_FOG);
    sceGuEnable(GU_TEXTURE_2D); sceGuEnable(GU_BLEND); sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0);
    sceGuTexMapMode(GU_TEXTURE_COORDS, 0, 0); sceGuTexMode(GU_PSM_8888, 0, 0, 0);
    sceGuTexFunc(GU_TFX_MODULATE, GU_TCC_RGBA); sceGuTexFilter(GU_LINEAR, GU_LINEAR); sceGuTexWrap(GU_CLAMP, GU_CLAMP);
    for (int n = 0; n < ne; n++) {
        const H2E *e = &el[n];
        if (e->tex < 0 || e->tex >= nt || (e->peran == 3 && e->param != 10000)) continue;
        static int mw_unit = 0;
        int sel = -1;
        if (e->peran == 8) { int s = (int)(kmh * (mw_unit ? 1.0f : 0.621371f) + 0.5f); if (s > 999) s = 999; int bagi = e->param == 0 ? 100 : e->param == 1 ? 10 : 1; if (e->param < 2 && s < bagi) continue; sel = (s / bagi) % 10; }
        if (e->peran == 9) sel = mdr ? 11 : gg + 1;
        if (e->peran == 10 && e->param != mw_unit) continue;
        float u0 = sel < 0 ? 0.0f : sel * 16.0f, u1 = sel < 0 ? (float)tw[e->tex] : u0 + 16.0f;
        float putar = 0.0f; /* radian, searah jarum jam */
        if (e->peran == 1) { static float jrm = 800.0f; jrm += (rpm - jrm) * 0.25f; putar = (66.0f + 228.0f * jrm / 10000.0f) * 0.0174533f; }
        if (e->peran == 2) putar = -g * 0.7854f;
        float c = cosf(putar), sn = sinf(putar);
        HT *v = (HT *)sceGuGetMemory(4 * sizeof(HT));
        for (int i = 0; i < 4; i++) {
            float lx = (i & 1) ? e->w / 2 : -e->w / 2, ly = (i & 2) ? e->h / 2 : -e->h / 2;
            float rx = lx * c - ly * sn, ry = lx * sn + ly * c;
            v[i] = (HT){ (i & 1) ? u1 : u0, (i & 2) ? (float)th[e->tex] : 0.0f, e->c,
                         e->x + e->m[0] * rx + e->m[1] * ry, e->y + e->m[2] * rx + e->m[3] * ry, 0.0f };
        }
        sceGuTexImage(0, tw[e->tex], th[e->tex], tw[e->tex], px[e->tex]); sceGuTexFlush();
        sceGuDrawArray(GU_TRIANGLE_STRIP, GU_TEXTURE_32BITF | GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_2D, 4, 0, v);
    }
    sceGuTexMode(GU_PSM_DXT3, 0, 0, 0); sceGuTexWrap(GU_REPEAT, GU_REPEAT);
    sceGuSetAllStatus(st);
    return 1;
}

static void speedo(float laju) {
    static int ok = -1;
    if (ok < 0) {
        ok = 0;
        FILE *f = fopen("hud.bin", "rb");
        if (f) {
            char m[4];
            if (fread(m, 1, 4, f) == 4 && !memcmp(m, "HUD1", 4)) {
                int i = 0;
                for (; i < 5; i++) {
                    unsigned short wh[2]; unsigned int sz;
                    if (fread(wh, 2, 2, f) != 2 || fread(&sz, 4, 1, f) != 1 || sz > 16384 || fread(hpx[i], 1, sz, f) != sz) break;
                }
                ok = i == 5;
            }
            fclose(f);
            sceKernelDcacheWritebackAll();
        }
    }
    if (!ok) return;
    float kmh = fabsf(laju) * 3.6f;
    const float S = 88.0f, k = S / 128.0f, ox = 430.0f - S / 2, oy = 222.0f - S / 2;
    int st = sceGuGetAllStatus();
    sceGuDisable(GU_DEPTH_TEST); sceGuDisable(GU_LIGHTING); sceGuDisable(GU_ALPHA_TEST); sceGuDisable(GU_STENCIL_TEST);
    sceGuDisable(GU_CULL_FACE); sceGuDisable(GU_FOG);
    sceGuEnable(GU_TEXTURE_2D); sceGuEnable(GU_BLEND); sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0);
    sceGuTexMapMode(GU_TEXTURE_COORDS, 0, 0); sceGuTexMode(GU_PSM_DXT3, 0, 0, 0);
    sceGuTexFunc(GU_TFX_MODULATE, GU_TCC_RGBA); sceGuTexFilter(GU_LINEAR, GU_LINEAR); sceGuTexWrap(GU_CLAMP, GU_CLAMP);
    const float kotak[4][2] = { { ox, oy }, { ox + S, oy }, { ox, oy + S }, { ox + S, oy + S } };
    hgambar(0, 128, 128, kotak);
    hgambar(1, 128, 128, kotak);
    /* jarum sementara mengikuti kecepatan 0-400, belum ada putaran mesin */
    static const float rasio[6] = { 4.1f, 2.53f, 1.67f, 1.23f, 1.0f, 0.83f };
    
    const float kali = 60.0f / (2.0f * 3.14159265f * 0.3433f) * 3.4f;
    float lj = fabsf(laju);
    int mdr = laju < -0.3f;
    if (mdr) gg = 0;
    else {
        while (gg < 5 && lj * kali * rasio[gg] > 8400.0f) gg++;
        while (gg > 0 && lj * kali * rasio[gg] < 8400.0f * rasio[gg] / rasio[gg - 1] - 200.0f) gg--;
    }
    float rpm = fmaxf(800.0f, fminf(9500.0f, lj * kali * (mdr ? 3.2f : rasio[gg])));
    rpm += selip_k * fmaxf(0.0f, 7800.0f - rpm);
    float a = 2.7402f + 3.9444f * rpm / 10000.0f, c = cosf(a), sn = sinf(a);
    float jar[4][2];
    for (int i = 0; i < 4; i++) {
        float lx = (i & 1) ? 16.0f : -16.0f, ly = (i & 2) ? 64.0f : -64.0f;
        jar[i][0] = ox + k * (64.0f + lx * sn + ly * c);
        jar[i][1] = oy + k * (66.0f - lx * c + ly * sn);
    }
    hgambar(2, 32, 128, jar);
    /* turbo sementara: naik saat melaju, turun saat melambat */
    static float lalu = 0.0f, g = 0.0f;
    float mau = fmaxf(-1.0f, fminf(1.0f, (kmh - lalu) * 1.2f));
    lalu = kmh; g += (mau - g) * 0.1f;
    const float tl[4][2] = { { ox, oy + 100.0f * k }, { ox + S, oy + 100.0f * k }, { ox, oy + 132.0f * k }, { ox + S, oy + 132.0f * k } };
    hgambar(3, 128, 32, tl);
    float a2 = 1.5708f - g * 0.7854f, c2 = cosf(a2), s2 = sinf(a2);
    float jt[4][2];
    for (int i = 0; i < 4; i++) {
        float lx = (i & 1) ? 16.0f : -16.0f, ly = (i & 2) ? 64.0f : -64.0f;
        jt[i][0] = ox + k * (64.0f + lx * s2 + ly * c2);
        jt[i][1] = oy + k * (66.0f - lx * c2 + ly * s2);
    }
    hgambar(4, 32, 128, jt);
    sceGuTexWrap(GU_REPEAT, GU_REPEAT);
    char t[8];
    snprintf(t, sizeof t, "%3d", (int)(kmh + 0.5f));
    sceGuDisable(GU_TEXTURE_2D);
    HudV *v = (HudV *)sceGuGetMemory(4 * 64 * 2 * sizeof(HudV)), *o = v;
    int px = (int)(ox + S / 2) - 11, py = (int)(oy + 53.0f);
    {
        char ch = mdr ? 'R' : (char)('1' + gg);
        int gx = (int)(ox + S / 2) - 4, gy = (int)(oy + 26.0f);
        for (int r = 0; r < 8; r++) for (int b = 0; b < 8; b++) if (huruf(ch, r) & (0x80 >> b)) {
            o[0] = (HudV){ 0xFF202020, gx + b, gy + r, 0 };
            o[1] = (HudV){ 0xFF202020, gx + b + 1, gy + r + 1, 0 };
            o += 2;
        }
    }
    for (const char *q = t; *q; q++, px += 8)
        for (int r = 0; r < 8; r++) for (int b = 0; b < 8; b++) if (huruf(*q, r) & (0x80 >> b)) {
            o[0] = (HudV){ 0xFF202020, px + b * 2, py + r * 2, 0 };
            o[1] = (HudV){ 0xFF202020, px + b * 2 + 2, py + r * 2 + 2, 0 };
            o += 2;
        }
    if (o > v) sceGuDrawArray(GU_SPRITES, GU_COLOR_8888 | GU_VERTEX_16BIT | GU_TRANSFORM_2D, o - v, 0, v);
    sceGuSetAllStatus(st);
}
static void hud(float x, float y, float z, float ang, unsigned cpu, unsigned gbr, unsigned gpu, unsigned draw, unsigned tri) {
    static unsigned lalu = 0, pc = 0, n = 0, sc = 0, sg = 0, sp = 0; static float fps = 0, mc = 0, mg = 0, mp = 0;
    unsigned kini = sceKernelGetSystemTimeLow();
    sc += cpu >= pc ? cpu - pc : cpu; pc = cpu; sg += gbr; sp += gpu;
    if (++n >= 15) { fps = 15000000.0f / (float)(kini - lalu); mc = sc / 15000.0f; mg = sg / 15000.0f; mp = sp / 15000.0f; lalu = kini; n = sc = sg = sp = 0; }
    char t[200]; snprintf(t, sizeof t, "FPS %.0f  CPU %.1f  GBR %.1f  GPU %.1f ms\nPOS %.1f %.1f %.1f  ARAH %.2f\nDRAW %u  TRI %u", fps, mc, mg, mp, x, y, z, ang, draw, tri);
    int num = 0;
    for (char *q = t; *q; q++) if (*q != '\n') for (int r = 0; r < 8; r++) num += __builtin_popcount(huruf(*q, r));
    HudV *v = (HudV *)sceGuGetMemory((num + 1) * 2 * sizeof(HudV)), *o = v;
    o[0] = (HudV){ 0x50000000, 0, 0, 0 }; o[1] = (HudV){ 0x50000000, 170, 24, 0 }; o += 2;
    int px = 3, py = 3;
    for (char *q = t; *q; q++) {
        if (*q == '\n') { px = 3; py += 7; continue; }
        for (int r = 0; r < 8; r++) for (int b = 0; b < 8; b++) if (huruf(*q, r) & (0x80 >> b)) {
            o[0] = (HudV){ 0xFF00FFFF, px + b, py + r, 0 }; o[1] = (HudV){ 0xFF00FFFF, px + b + 1, py + r + 1, 0 }; o += 2;
        }
        px += 4;
    }
    int st = sceGuGetAllStatus();
    sceGuDisable(GU_TEXTURE_2D); sceGuDisable(GU_DEPTH_TEST); sceGuDisable(GU_LIGHTING); sceGuDisable(GU_ALPHA_TEST);
    sceGuEnable(GU_BLEND); sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0); sceGuDisable(GU_CULL_FACE); sceGuDisable(GU_FOG);
    sceGuDrawArray(GU_SPRITES, GU_COLOR_8888 | GU_VERTEX_16BIT | GU_TRANSFORM_2D, o - v, 0, v);
    sceGuSetAllStatus(st);
}

#include <malloc.h>
static void matahari(const char *dir) {
    typedef struct { int tex, alfa; float terang, ukuran, gx, gy; unsigned int warna; int sudut; float sapu; } SL;
    typedef struct { float s, t; unsigned int c; float x, y, z; } SV;
    static int siap = 0; static unsigned int n = 0; static SL L[6]; static void *tx[2];
    if (!siap) {
        siap = -1;
        char q[300]; snprintf(q, sizeof q, "%smatahari.bin", dir);
        FILE *f = fopen(q, "rb");
        if (!f) return;
        char m[4];
        int ok = fread(m, 1, 4, f) == 4 && m[0] == 'M' && m[3] == 'T' && fread(&n, 4, 1, f) == 1 && n <= 6 && fread(L, 36, n, f) == n;
        for (int i = 0; i < 2 && ok; i++) { tx[i] = memalign(16, 65536); ok = tx[i] && fread(tx[i], 1, 65536, f) == 65536; }
        fclose(f);
        if (ok) { sceKernelDcacheWritebackAll(); siap = 1; }
    }
    if (siap != 1) return;
    const float az = 1.637f, el = 0.361f, jr = 50.0f, skala = 0.095f; /* ISO SUNSET: 4500,-300,1700 */
    float sa = sinf(az), ca = cosf(az), se = sinf(el), ce = cosf(el);
    float px = sa * ce * jr, py = ca * ce * jr, pz = se * jr;
    static const int Q[6][2] = { {0,0}, {1,0}, {1,1}, {0,0}, {1,1}, {0,1} };
    sceGumLoadIdentity();
    sceGuEnable(GU_TEXTURE_2D); sceGuEnable(GU_BLEND);
    sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_FIX, 0, 0xFFFFFFFF);
    sceGuTexMode(GU_PSM_8888, 0, 0, 0); sceGuTexFunc(GU_TFX_MODULATE, GU_TCC_RGBA);
    sceGuTexWrap(GU_CLAMP, GU_CLAMP);
    for (unsigned int k = 0; k < n; k++) {
        const SL *l = &L[k];
        float hs = l->ukuran * skala * 0.5f, sd = l->sudut * (2.0f * GU_PI / 65536.0f), cr = cosf(sd), sr = sinf(sd);
        float al = l->terang * 255.0f * (1.0f - hujan_mendung);
        al = al < 0 ? 0 : al > 255 ? 255 : al;
        unsigned int col = (l->warna & 0x00FFFFFF) | ((unsigned int)al << 24);
        SV *v = (SV *)sceGuGetMemory(96 * sizeof(SV)), *o = v;
        for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) for (int c = 0; c < 6; c++) {
            float s = (i + Q[c][0]) * 0.25f, t = (j + Q[c][1]) * 0.25f;
            float u = (s * 2 - 1) * hs, w = (1 - t * 2) * hs;
            float ur = u * cr - w * sr + l->gx * skala, wr = u * sr + w * cr - l->gy * skala;
            *o++ = (SV){ s, t, col, px + ca * ur - sa * se * wr, py - sa * ur - ca * se * wr, pz + ce * wr };
        }
        sceGuTexImage(0, 128, 128, 128, tx[l->tex ? 1 : 0]);
        sceGumDrawArray(GU_TRIANGLES, GU_TEXTURE_32BITF | GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_3D, 96, 0, v);
    }
    sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0);
    sceGuTexWrap(GU_REPEAT, GU_REPEAT); sceGuTexFunc(GU_TFX_REPLACE, GU_TCC_RGBA);
    sceGuDisable(GU_TEXTURE_2D);
}
/* pantulan langit di aspal */
static const void *kp_pix; static unsigned int kp_w, kp_h, kp_dasar;
static unsigned int __attribute__((aligned(16))) kp_pal[256];
static float kp_basah; static int kp_mati; static float kp_mx, kp_my, kp_mz, kp_arah; static int kp_flip, kp_n;
static unsigned int *genangan_tex(void);
static void langit(const char *dir, int flip) {
    static int siap = 0;
    static unsigned nv[2], ni[2], w[2], h[2];
    static void *pal[2], *pix[2], *ver[2], *idx[2];
    if (!siap) {
        siap = -1;
        char lp[300]; snprintf(lp, sizeof lp, "%slangit.bin", dir);
        FILE *lf = fopen(lp, "rb");
        if (!lf) return;
        char m[4]; int ok = fread(m, 1, 4, lf) == 4;
        for (int i = 0; i < 2 && ok; i++) {
            unsigned hd[4];
            if (fread(hd, 4, 4, lf) != 4) { ok = 0; break; }
            nv[i] = hd[0]; ni[i] = hd[1]; w[i] = hd[2]; h[i] = hd[3];
            pal[i] = memalign(16, 1024); pix[i] = memalign(16, w[i] * h[i]);
            ver[i] = memalign(16, nv[i] * 24); idx[i] = memalign(16, ni[i] * 2);
            ok = pal[i] && pix[i] && ver[i] && idx[i]
                && fread(pal[i], 1, 1024, lf) == 1024 && fread(pix[i], 1, w[i] * h[i], lf) == w[i] * h[i]
                && fread(ver[i], 24, nv[i], lf) == nv[i] && fread(idx[i], 2, ni[i], lf) == ni[i];
        }
        fclose(lf);
        if (ok) {
            unsigned int *c0 = (unsigned int *)pal[0], r = 0, g = 0, b = 0, n = w[0] * h[0];
            for (unsigned int j = 0; j < n; j++) { unsigned int c = c0[((unsigned char *)pix[0])[j]]; r += c & 255; g += (c >> 8) & 255; b += (c >> 16) & 255; }
            kp_dasar = n ? (r / n) | ((g / n) << 8) | ((b / n) << 16) : 0x665040u;
            for (int j = 0; j < 256; j++) kp_pal[j] = (((unsigned int *)pal[1])[j] & 0xff000000u) | 0x00cdc3beu;
            kp_pix = pix[1]; kp_w = w[1]; kp_h = h[1];
            genangan_tex();
            sceKernelDcacheWritebackAll(); siap = 1;
        }
    }
    kp_flip = flip; kp_n = 0;
    kp_basah = hujan_deras > 0.05f ? fminf(1.0f, kp_basah + 1.0f / 450.0f) : fmaxf(0.0f, kp_basah - 1.0f / 900.0f);
    if (siap != 1) return;
    int st = sceGuGetAllStatus();
    sceGuDisable(GU_DEPTH_TEST); sceGuDisable(GU_LIGHTING); sceGuDisable(GU_ALPHA_TEST);
    sceGuDisable(GU_CULL_FACE); sceGuDisable(GU_FOG); sceGuEnable(GU_CLIP_PLANES); sceGuEnable(GU_TEXTURE_2D);
    sceGuDepthMask(GU_TRUE);
    sceGuTexFilter(GU_LINEAR, GU_LINEAR); sceGuTexWrap(GU_REPEAT, GU_REPEAT);
    sceGuTexScale(1.0f, 1.0f); sceGuTexOffset(0.0f, 0.0f);
    sceGuClutMode(GU_PSM_8888, 0, 0xff, 0);
    sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0);
    ScePspFVector3 sk = { 0.009f, 0.009f, 0.009f };
    sceGumPushMatrix(); sceGumLoadIdentity(); sceGumScale(&sk);
    for (int i = 0; i < 2; i++) {
        if (i) sceGuEnable(GU_BLEND); else sceGuDisable(GU_BLEND);
        sceGuClutLoad(32, pal[i]);
        sceGuTexMode(GU_PSM_T8, 0, 0, 0);
        sceGuTexFunc(GU_TFX_REPLACE, i ? GU_TCC_RGBA : GU_TCC_RGB);
        sceGuTexImage(0, w[i], h[i], w[i], pix[i]);
        sceGumDrawArray(GU_TRIANGLES, GU_TEXTURE_32BITF | GU_COLOR_8888 | GU_VERTEX_32BITF | GU_INDEX_16BIT | GU_TRANSFORM_3D, ni[i], idx[i], ver[i]);
    }
    matahari(dir);
    sceGumPopMatrix();
    sceGuDepthMask(GU_FALSE);
    sceGuTexScale(1.0f, flip ? -1.0f : 1.0f); sceGuTexOffset(0.0f, flip ? 1.0f : 0.0f);
    sceGuSetAllStatus(st);
}
static void bayangan(void) {
    typedef struct { unsigned int c; float x, y, z; } BV;
    static const float T[12][2] = { {2.2f,0.5f}, {1.9f,0.85f}, {1.0f,0.95f}, {-1.0f,0.95f}, {-1.9f,0.85f}, {-2.2f,0.5f},
        {-2.2f,-0.5f}, {-1.9f,-0.85f}, {-1.0f,-0.95f}, {1.0f,-0.95f}, {1.9f,-0.85f}, {2.2f,-0.5f} };
    BV *a = (BV *)sceGuGetMemory(14 * sizeof(BV)), *b = (BV *)sceGuGetMemory(26 * sizeof(BV));
    float z = 0.08f * TSC;
    a[0] = (BV){ 0xA0000000, 0.0f, 0.0f, z };
    for (int i = 0; i <= 12; i++) {
        float x = T[i % 12][0] * 0.85f * TSC, y = T[i % 12][1] * 0.85f * TSC;
        a[i + 1] = (BV){ 0xA0000000, x, y, z };
        b[2 * i] = a[i + 1];
        b[2 * i + 1] = (BV){ 0x00000000, x * 1.18f, y * 1.3f, z };
    }
    int st = sceGuGetAllStatus();
    sceGuDisable(GU_TEXTURE_2D); sceGuDisable(GU_LIGHTING); sceGuDisable(GU_ALPHA_TEST); sceGuDisable(GU_CULL_FACE);
    sceGuEnable(GU_BLEND); sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0);
    sceGuDepthMask(GU_TRUE);
    sceGumDrawArray(GU_TRIANGLE_FAN, GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_3D, 14, 0, a);
    sceGumDrawArray(GU_TRIANGLE_STRIP, GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_3D, 26, 0, b);
    sceGuDepthMask(GU_FALSE);
    sceGuSetAllStatus(st);
}
typedef struct { unsigned int c; float x, y, z; } PV;
static void pantul(const PV *t) {
    int st = sceGuGetAllStatus();
    sceGumLoadIdentity();
    sceGuDisable(GU_TEXTURE_2D); sceGuDisable(GU_LIGHTING); sceGuDisable(GU_ALPHA_TEST); sceGuDisable(GU_CULL_FACE);
    sceGuEnable(GU_DEPTH_TEST); sceGuEnable(GU_CLIP_PLANES); sceGuEnable(GU_BLEND); sceGuDepthMask(GU_TRUE);
    sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_FIX, 0, 0xffffff);
    for (int k = 0; k < 2; k++) {
        PV *v = (PV *)sceGuGetMemory(26 * sizeof(PV));
        for (int n = 0; n < 13; n++) { v[2 * n] = t[3 * n + k]; v[2 * n + 1] = t[3 * n + k + 1]; }
        sceGumDrawArray(GU_TRIANGLE_STRIP, GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_3D, 26, 0, v);
    }
    sceGuDepthMask(GU_FALSE);
    sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0);
    sceGuSetAllStatus(st);
}
/* cahaya lampu BMW, posisi dari penanda di GEOMETRY.BIN */
static void cahaya_mobil(float x, float y, float z, float r, unsigned int w) {
    x *= TSC; y *= TSC; z = (z + 0.10f) * TSC; r *= TSC; /* sama dengan skala mobil; 0.10 = z terendah car.bin */
    PV *v = (PV *)sceGuGetMemory(14 * sizeof(PV));
    v[0] = (PV){ w, x, y, z };
    for (int i = 0; i <= 12; i++) {
        float a = i * GU_PI / 6.0f;
        v[i + 1] = (PV){ w & 0x00ffffff, x, y + cosf(a) * r, z + sinf(a) * r };
    }
    sceGumDrawArray(GU_TRIANGLE_FAN, GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_3D, 14, 0, v);
}
static void lampu_mobil(int mundur) {
    int st = sceGuGetAllStatus();
    sceGuDisable(GU_TEXTURE_2D); sceGuDisable(GU_LIGHTING); sceGuDisable(GU_ALPHA_TEST); sceGuDisable(GU_CULL_FACE);
    sceGuEnable(GU_DEPTH_TEST); sceGuEnable(GU_BLEND); sceGuDepthMask(GU_TRUE);
    sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_FIX, 0, 0xffffff);
    for (int k = -1; k <= 1; k += 2) {
        cahaya_mobil(2.31f, k * 0.58f, 0.47f, 0.18f, 0x80fff4e8);
        if (mundur) cahaya_mobil(-2.04f, k * 0.43f, 0.66f, 0.08f, 0xffffffff);
    }
    sceGuDepthMask(GU_FALSE);
    sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0);
    sceGuSetAllStatus(st);
}
/* jejak nitro: profil dari glow02.bin (ISO); warna, panjang, putus-putus buatan sendiri */
static unsigned char jg[32]; static int jg_ada = 0;
static void muat_jejak(const char *dir) {
    char q[300]; snprintf(q, sizeof q, "%sglow02.bin", dir);
    FILE *f = fopen(q, "rb");
    if (f) { jg_ada = fread(jg, 1, 32, f) == 32; fclose(f); }
}
static void jejak(float w[2][3], float mx, float my, float mz, float k) {
    static float h[2][32][3]; static int n = 0;
    if (k <= 0.0f || !jg_ada) { n = 0; return; }
    if (n) { float dx = w[0][0] - h[0][0][0], dy = w[0][1] - h[0][0][1];
             if (dx * dx + dy * dy > 64.0f * TSC * TSC) n = 0; }
    int st = sceGuGetAllStatus();
    sceGumMatrixMode(GU_MODEL); sceGumLoadIdentity();
    sceGuDisable(GU_TEXTURE_2D); sceGuDisable(GU_LIGHTING); sceGuDisable(GU_ALPHA_TEST); sceGuDisable(GU_CULL_FACE); sceGuDisable(GU_FOG);
    sceGuEnable(GU_DEPTH_TEST); sceGuEnable(GU_CLIP_PLANES); sceGuEnable(GU_BLEND); sceGuDepthMask(GU_TRUE);
    sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_FIX, 0, 0xffffff);
    float pjg = 3.5f * TSC, isi = 0.5f * TSC, pola = 0.9f * TSC, lebar = 0.22f * TSC;
    for (int t = 0; t < 2; t++) {
        float a[3] = { w[t][0], w[t][1], w[t][2] }, d = 0.0f;
        for (int i = 0; i < n && d < pjg; i++) {
            float *b = h[t][i], vx = b[0] - a[0], vy = b[1] - a[1], vz = b[2] - a[2];
            float l = sqrtf(vx * vx + vy * vy + vz * vz), u = 0.0f;
            while (l > 0.0001f && u < l && d + u < pjg) {
                float f = fmodf(d + u, pola);
                int nyala = f < isi - 0.00001f;
                float lj = (nyala ? isi - f : pola - f) + 0.00001f, u1 = fminf(l, u + lj);
                if (nyala) {
                    float p0[3], p1[3];
                    for (int c = 0; c < 3; c++) { float v = b[c] - a[c]; p0[c] = a[c] + v * (u / l); p1[c] = a[c] + v * (u1 / l); }
                    float ex = p0[0] - mx, ey = p0[1] - my, ez = p0[2] - mz;
                    float sx = vy * ez - vz * ey, sy = vz * ex - vx * ez, sz = vx * ey - vy * ex;
                    float sl = sqrtf(sx * sx + sy * sy + sz * sz);
                    if (sl > 0.000001f) {
                        sx *= lebar / sl; sy *= lebar / sl; sz *= lebar / sl;
                        float s0 = fmaxf(0.0f, 1.0f - (d + u) / pjg), s1 = fmaxf(0.0f, 1.0f - (d + u1) / pjg);
                        PV *v = (PV *)sceGuGetMemory(48 * sizeof(PV));
                        for (int j = 0; j < 8; j++) {
                            float q0 = j / 4.0f - 1.0f, q1 = (j + 1) / 4.0f - 1.0f;
                            float g0 = jg[j * 31 / 8] * k, g1 = jg[(j + 1) * 31 / 8] * k;
                            PV A = { 0x003c5aff | ((unsigned int)(g0 * s0) << 24), p0[0] - mx + sx * q0, p0[1] - my + sy * q0, p0[2] - mz + sz * q0 };
                            PV B = { 0x003c5aff | ((unsigned int)(g1 * s0) << 24), p0[0] - mx + sx * q1, p0[1] - my + sy * q1, p0[2] - mz + sz * q1 };
                            PV C = { 0x003c5aff | ((unsigned int)(g0 * s1) << 24), p1[0] - mx + sx * q0, p1[1] - my + sy * q0, p1[2] - mz + sz * q0 };
                            PV E = { 0x003c5aff | ((unsigned int)(g1 * s1) << 24), p1[0] - mx + sx * q1, p1[1] - my + sy * q1, p1[2] - mz + sz * q1 };
                            PV *o = v + 6 * j; o[0] = A; o[1] = B; o[2] = C; o[3] = B; o[4] = E; o[5] = C;
                        }
                        sceGumDrawArray(GU_TRIANGLES, GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_3D, 48, 0, v);
                    }
                }
                u = u1;
            }
            d += l; a[0] = b[0]; a[1] = b[1]; a[2] = b[2];
        }
    }
    float gx = w[0][0] - h[0][0][0], gy = w[0][1] - h[0][0][1];
    if (!n || gx * gx + gy * gy > 0.04f * TSC * TSC) {
        for (int t = 0; t < 2; t++) {
            memmove(h[t][1], h[t][0], 31 * sizeof h[t][0]);
            memcpy(h[t][0], w[t], sizeof h[t][0]);
        }
        if (n < 32) n++;
    }
    sceGuSetAllStatus(st);
}
/* lampu dunia: lampu_dunia.bin dari skrip/final/18_lampu_dunia.py; warna dan ukuran coba-coba */
typedef struct { float x, y, z; int j; } LDunia;
static LDunia *ld; static int n_ld;
static void muat_lampu_dunia(const char *dir) {
    char q[300], m[4]; int n = 0;
    snprintf(q, sizeof q, "%slampu_dunia.bin", dir);
    FILE *f = fopen(q, "rb");
    if (!f) return;
    if (fread(m, 1, 4, f) == 4 && !memcmp(m, "MWLD", 4) && fread(&n, 4, 1, f) == 1 && n > 0 && n < 8000
        && (ld = malloc(n * sizeof *ld)) != NULL) n_ld = fread(ld, sizeof *ld, n, f);
    fclose(f);
}
static void lampu_dunia(float cx, float cy, float ang, ScePspFVector3 mata) {
    static const unsigned int warna[5] = { 0x90b0e8ff, 0xc000c0ff, 0xd00080ff, 0xc00080ff, 0xa000d0ff };
    static const float jari[5] = { 0.6f, 0.35f, 0.4f, 0.15f, 0.5f };
    if (!n_ld) return;
    float fx = sinf(ang), fy = cosf(ang), jauh = 150.0f * TSC;
    int kedip = (sceKernelGetSystemTimeLow() / 500000) & 1, n = 0;
    int st = sceGuGetAllStatus();
    sceGumLoadIdentity();
    sceGuDisable(GU_TEXTURE_2D); sceGuDisable(GU_LIGHTING); sceGuDisable(GU_ALPHA_TEST); sceGuDisable(GU_CULL_FACE);
    sceGuEnable(GU_DEPTH_TEST); sceGuEnable(GU_CLIP_PLANES); sceGuEnable(GU_BLEND); sceGuDepthMask(GU_TRUE);
    sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_FIX, 0, 0xffffff);
    for (int i = 0; i < n_ld && n < 64; i++) {
        const LDunia *l = &ld[i];
        float dx = l->x - cx, dy = l->y - cy;
        if (l->j < 0 || l->j > 4 || dx * dx + dy * dy > jauh * jauh || dx * fx + dy * fy < 0.0f) continue;
        if ((l->j == 1 || l->j == 2) && !kedip) continue;
        float r = jari[l->j] * TSC, x = l->x - mata.x, y = l->y - mata.y, z = l->z - mata.z;
        unsigned int w = warna[l->j];
        PV *v = (PV *)sceGuGetMemory(10 * sizeof(PV));
        v[0] = (PV){ w, x, y, z };
        for (int k = 0; k <= 8; k++) {
            float a = k * GU_PI / 4.0f, c = cosf(a) * r;
            v[k + 1] = (PV){ w & 0x00ffffff, x + fy * c, y - fx * c, z + sinf(a) * r };
        }
        sceGumDrawArray(GU_TRIANGLE_FAN, GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_3D, 10, 0, v);
        n++;
    }
    sceGuDepthMask(GU_FALSE);
    sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0);
    sceGuSetAllStatus(st);
}
static float lm_zm, lm_pos[24][3]; static const void *lm_kunci[24]; static int lm_n;
static void *air_px(void) {
    static int siap = 0; static unsigned char *p = NULL;
    if (!siap) {
        siap = -1;
        char q[300]; snprintf(q, sizeof q, "%sair.bin", tdir);
        FILE *f = fopen(q, "rb");
        if (f) { p = (unsigned char *)memalign(16, 13 * 4096); if (p && fread(p, 4096, 13, f) == 13) { sceKernelDcacheWritebackAll(); siap = 1; } fclose(f); }
    }
    return siap == 1 ? p + 4096 * ((sceKernelGetSystemTimeLow() / 66666u) % 13u) : NULL;
}
static void laut(float cx, float cy) {
    typedef struct { float x, y; unsigned int a, n; } LB;
    static int siap = 0; static unsigned int nb = 0, nv = 0; static LB *lb = NULL; static TVtx *lv = NULL;
    if (!siap) {
        siap = -1;
        char q[300]; snprintf(q, sizeof q, "%slaut.bin", tdir);
        FILE *f = fopen(q, "rb");
        if (f) {
            if (fread(&nb, 4, 1, f) == 1 && fread(&nv, 4, 1, f) == 1 && nb < 4096 && nv < 200000) {
                lb = (LB *)malloc(nb * sizeof(LB)); lv = (TVtx *)memalign(16, nv * sizeof(TVtx));
                if (lb && lv && fread(lb, sizeof(LB), nb, f) == nb && fread(lv, sizeof(TVtx), nv, f) == nv) { sceKernelDcacheWritebackAll(); siap = 1; }
            }
            fclose(f);
        }
    }
    void *px = air_px();
    if (siap != 1 || !px) return;
    sceGuEnable(GU_DEPTH_TEST); sceGuEnable(GU_CLIP_PLANES); sceGuEnable(GU_TEXTURE_2D);
    sceGuDisable(GU_CULL_FACE); sceGuDisable(GU_BLEND); sceGuDisable(GU_LIGHTING); sceGuDisable(GU_ALPHA_TEST);
    sceGuTexMode(GU_PSM_DXT3, 0, 0, 0); sceGuTexFunc(GU_TFX_MODULATE, GU_TCC_RGB); sceGuTexImage(0, 64, 64, 64, px);
    for (unsigned int k = 0; k < nb; k++) {
        float dx = lb[k].x - cx, dy = lb[k].y - cy;
        if (dx * dx + dy * dy > 90.0f * 90.0f) continue;
        sceGumDrawArray(GU_TRIANGLES, GU_TEXTURE_32BITF | GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_3D, lb[k].n, 0, lv + lb[k].a);
    }
}
static int kilap_jalan(unsigned int h) {
    static const unsigned int J[] = { 0xd5a08d5fu, 0x4921de2eu, 0xdbd32c25u, 0x28cd68e6u, 0xdb34b2a4u, 0xaa52ce6bu, 0x961c1aefu, 0xdbd78f2du, 0xc48ab616u };
    for (unsigned int i = 0; i < sizeof J / sizeof J[0]; i++) if (J[i] == h) return 1;
    return 0;
}
static void gambar_tol(float cx, float cy) {
    typedef struct { float x0, x1, y0, y1; unsigned int h, n; } TL;
    static int siap = 0; static unsigned int ng = 0; static TL g[1024]; static TVtx *v[1024];
    if (!siap) {
        siap = -1;
        char q[300]; snprintf(q, sizeof q, "%stol.bin", tdir);
        FILE *f = fopen(q, "rb");
        if (f) {
            char m[4];
            if (fread(m, 1, 4, f) == 4 && memcmp(m, "MWTL", 4) == 0 && fread(&ng, 4, 1, f) == 1 && ng <= 1024) {
                unsigned int i;
                for (i = 0; i < ng; i++) {
                    if (fread(&g[i], sizeof(TL), 1, f) != 1) break;
                    v[i] = (TVtx *)memalign(16, g[i].n * sizeof(TVtx));
                    if (!v[i] || fread(v[i], sizeof(TVtx), g[i].n, f) != g[i].n) break;
                }
                if (i == ng) { sceKernelDcacheWritebackAll(); siap = 1; }
            }
            fclose(f);
        }
    }
    if (siap != 1) return;
    int dekat = 0;
    for (unsigned int i = 0; i < ng && !dekat; i++) {
        float dx = cx < g[i].x0 ? g[i].x0 - cx : cx > g[i].x1 ? cx - g[i].x1 : 0.0f;
        float dy = cy < g[i].y0 ? g[i].y0 - cy : cy > g[i].y1 ? cy - g[i].y1 : 0.0f;
        dekat = dx * dx + dy * dy < 15.0f * 15.0f; /* 300 m */
    }
    if (!dekat) return;
    sceGuEnable(GU_DEPTH_TEST); sceGuEnable(GU_CLIP_PLANES); sceGuDisable(GU_CULL_FACE); sceGuDisable(GU_BLEND); sceGuDisable(GU_LIGHTING); sceGuDisable(GU_FOG);
    for (unsigned int i = 0; i < ng; i++) {
        CTex *tx = cari_tex(g[i].h);
        if (tx) {
            sceGuEnable(GU_TEXTURE_2D);
            if (tx->f >> 8) sceGuEnable(GU_ALPHA_TEST); else sceGuDisable(GU_ALPHA_TEST);
            sceGuTexMode((tx->f & 255) == 34 ? GU_PSM_DXT1 : GU_PSM_DXT3, 0, 0, 0);
            sceGuTexFunc(GU_TFX_MODULATE, GU_TCC_RGBA);
            sceGuTexImage(0, tx->w, tx->ht, tx->w, tx->px);
        } else { sceGuDisable(GU_TEXTURE_2D); sceGuDisable(GU_ALPHA_TEST); }
        sceGumDrawArray(GU_TRIANGLES, GU_TEXTURE_32BITF | GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_3D, g[i].n, 0, v[i]);
    }
}
/* daftar tampak asli game: wilayah mobil menentukan kelompok seksi yang digambar */
static const unsigned int *tampak_bit = NULL; static unsigned int tampak_n = 0;
static int di_dalam(const float *q, unsigned int n, float x, float y) {
    int r = 0;
    for (unsigned int i = 0, j = n - 1; i < n; j = i++)
        if ((q[2 * i + 1] > y) != (q[2 * j + 1] > y) && x < (q[2 * j] - q[2 * i]) * (y - q[2 * i + 1]) / (q[2 * j + 1] - q[2 * i + 1]) + q[2 * i]) r = !r;
    return r;
}
static void pilih_tampak(float cx, float cy) {
    static int siap = 0, kini = -1; static unsigned int ns, ng, nw, *bit, *npt; static float **pt;
    if (!siap) {
        siap = -1;
        char q[300]; snprintf(q, sizeof q, "%stampak.bin", tdir);
        FILE *f = fopen(q, "rb");
        if (!f) return;
        char m[4];
        if (fread(m, 1, 4, f) == 4 && !memcmp(m, "MWVS", 4) && fread(&ns, 4, 1, f) == 1 && fread(&ng, 4, 1, f) == 1 && fread(&nw, 4, 1, f) == 1 && ns < 2000 && nw < 2048) {
            bit = (unsigned int *)malloc(ns * nw * 4); npt = (unsigned int *)malloc(ns * 4); pt = (float **)malloc(ns * sizeof(float *));
            unsigned int i = 0;
            if (bit && npt && pt) for (; i < ns; i++) {
                if (fread(&npt[i], 4, 1, f) != 1 || npt[i] > 256) break;
                pt[i] = (float *)malloc(npt[i] * 8);
                if (!pt[i] || fread(pt[i], 8, npt[i], f) != npt[i] || fread(bit + i * nw, 4, nw, f) != nw) break;
            }
            if (ns && i == ns) siap = 1;
        }
        fclose(f);
    }
    if (siap != 1) return;
    if (kini < 0 || !di_dalam(pt[kini], npt[kini], cx, cy))
        for (unsigned int i = 0; i < ns; i++) if (di_dalam(pt[i], npt[i], cx, cy)) { kini = i; break; }
    if (kini >= 0) { tampak_bit = bit + kini * nw; tampak_n = ng; }
}
static void gambar_bagian(const TPart *p) {
    unsigned int a = 0, n = 0;
    if (!p->l || !tampak_bit) n = p->ni;
    else for (unsigned int j = 0; j < p->nl; j++) {
        const Lari *l = &p->l[j];
        if (((l->g & 0x7fff) < tampak_n && !(tampak_bit[(l->g & 0x7fff) >> 5] & (1u << (l->g & 31)))) || l->a + l->n > p->ni) continue;
        if (n && a + n == l->a) n += l->n;
        else {
            if (n) sceGumDrawArray(GU_TRIANGLES, GU_TEXTURE_32BITF | GU_COLOR_8888 | GU_VERTEX_32BITF | GU_INDEX_16BIT | GU_TRANSFORM_3D, n, p->i + a, p->v);
            a = l->a; n = l->n;
        }
    }
    if (n) sceGumDrawArray(GU_TRIANGLES, GU_TEXTURE_32BITF | GU_COLOR_8888 | GU_VERTEX_32BITF | GU_INDEX_16BIT | GU_TRANSFORM_3D, n, p->i + a, p->v);
}
#define KP_MAKS 24000
static unsigned int *genangan_tex(void) {
    static unsigned int *t = NULL;
    static const int B[7][3] = { {30,40,17}, {112,22,9}, {200,70,21}, {70,128,11}, {160,150,15}, {40,208,20}, {214,222,10} };
    if (t) return t;
    t = (unsigned int *)memalign(16, 256 * 256 * 4);
    if (!t) return NULL;
    const float w = 2.0f * GU_PI / 256.0f;
    for (int y = 0; y < 256; y++) for (int x = 0; x < 256; x++) {
        float gx = x + 6.0f * sinf(y * 7 * w) + 3.0f * sinf((x + y) * 13 * w);
        float gy = y + 5.0f * sinf(x * 9 * w) + 3.0f * sinf((x - y) * 11 * w);
        float a = 0.0f;
        for (int k = 0; k < 7; k++) {
            float dx = gx - B[k][0], dy = (gy - B[k][1]) * 1.5f;
            dx -= 256.0f * floorf(dx / 256.0f + 0.5f);
            dy -= 384.0f * floorf(dy / 384.0f + 0.5f);
            a = fmaxf(a, fminf(1.0f, fmaxf(0.0f, (B[k][2] - sqrtf(dx * dx + dy * dy)) / 4.0f)));
        }
        float m = 1.25f + 0.2f * sinf((x * 2 + y * 3) * w) + 0.12f * sinf((x * 5 - y * 4) * w);
        unsigned int r = (unsigned int)fminf(255.0f, (kp_dasar & 255) * m + 25.0f);
        unsigned int g = (unsigned int)fminf(255.0f, ((kp_dasar >> 8) & 255) * m + 25.0f);
        unsigned int b = (unsigned int)fminf(255.0f, ((kp_dasar >> 16) & 255) * m + 25.0f);
        t[y * 256 + x] = ((unsigned int)(a * 255.0f) << 24) | (b << 16) | (g << 8) | r;
    }
    sceKernelDcacheWritebackRange(t, 256 * 256 * 4);
    return t;
}
static void pantul_aspal(const TPart *p) {
    static TVtx *buf = NULL;
    if (!kp_pix || kp_basah <= 0.0f) return;
    unsigned int *gt = genangan_tex();
    if (!gt) return;
    if (!buf) buf = (TVtx *)memalign(16, KP_MAKS * sizeof(TVtx));
    if (!buf || kp_n + (int)p->nv > KP_MAKS) return;
    static unsigned short ib[36000], peta[65536];
    static unsigned int cap[65536], gil = 0;
    static int ni_pakai = 0;
    if (kp_n == 0) ni_pakai = 0;
    TVtx *v = buf + kp_n; unsigned short *ix = ib + ni_pakai;
    unsigned int nv = 0, ni = 0; gil++;
    const float R = 30.0f * TSC, R2 = R * R;
    unsigned int nl = (p->l && tampak_bit) ? p->nl : 1;
    for (unsigned int j = 0; j < nl; j++) {
        unsigned int aw = 0, jm = p->ni;
        if (p->l && tampak_bit) {
            const Lari *l = &p->l[j];
            if (((l->g & 0x7fff) < tampak_n && !(tampak_bit[(l->g & 0x7fff) >> 5] & (1u << (l->g & 31)))) || l->a + l->n > p->ni) continue;
            aw = l->a; jm = l->n;
        }
        for (unsigned int t = aw; t + 2 < aw + jm; t += 3) {
            int dekat = 0;
            for (int c = 0; c < 3; c++) {
                const TVtx *q0 = &p->v[p->i[t + c]];
                float ex = q0->x - kp_mx, ey = q0->y - kp_my;
                if (ex * ex + ey * ey < R2) { dekat = 1; break; }
            }
            if (!dekat || ni_pakai + ni + 3 > 36000) continue;
            for (int c = 0; c < 3; c++) {
                unsigned short o = p->i[t + c];
                if (cap[o] != gil) {
                    cap[o] = gil; peta[o] = nv;
                    float dx = p->v[o].x - kp_mx, dy = p->v[o].y - kp_my;
                    float d = sqrtf(dx * dx + dy * dy);
                    float k = 0.7f * kp_basah * fminf(1.0f, fmaxf(0.0f, (R - d) / (0.3f * R)));
                    v[nv] = p->v[o];
                    v[nv].u = (p->v[o].x * 0.8f + p->v[o].y * 0.6f) / (40.0f * TSC);
                    v[nv].v = (p->v[o].y * 0.8f - p->v[o].x * 0.6f) / (40.0f * TSC);
                    v[nv].c = ((unsigned int)(k * 255.0f) << 24) | 0x00ffffffu;
                    nv++;
                }
                ix[ni++] = peta[o];
            }
        }
    }
    if (!ni) return;
    kp_n += nv; ni_pakai += ni;
    sceKernelDcacheWritebackRange(v, nv * sizeof(TVtx));
    sceKernelDcacheWritebackRange(ix, ni * 2);
    TPart q = *p; q.v = v; q.i = ix; q.ni = ni; q.l = NULL;
    sceGuEnable(GU_TEXTURE_2D); sceGuDisable(GU_ALPHA_TEST); sceGuEnable(GU_BLEND);
    sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0);
    sceGuTexMode(GU_PSM_8888, 0, 0, 0); sceGuTexImage(0, 256, 256, 256, gt);
    sceGuTexFunc(GU_TFX_MODULATE, GU_TCC_RGBA); sceGuTexWrap(GU_REPEAT, GU_REPEAT);
    sceGuTexScale(1.0f, 1.0f); sceGuTexOffset(0.0f, 0.0f);
    gambar_bagian(&q);
    sceGuTexWrap(GU_REPEAT, GU_REPEAT);
    sceGuTexScale(1.0f, kp_flip ? -1.0f : 1.0f); sceGuTexOffset(0.0f, kp_flip ? 1.0f : 0.0f);
}
/* suasana sore: hangat kekuningan */
static void sore(void) {
    typedef struct { unsigned int c; short x, y, z; } SR;
    int st = sceGuGetAllStatus();
    sceGuDisable(GU_TEXTURE_2D); sceGuDisable(GU_DEPTH_TEST); sceGuDisable(GU_LIGHTING);
    sceGuDisable(GU_ALPHA_TEST); sceGuDisable(GU_CULL_FACE); sceGuDisable(GU_FOG);
    sceGuEnable(GU_BLEND); sceGuBlendFunc(GU_ADD, 0, GU_FIX, 0, 0xffffffu);
    SR *g = (SR *)sceGuGetMemory(2 * sizeof(SR));
    g[0] = (SR){ 0xff5c3a34u, 0, 0, 0 }; g[1] = (SR){ 0xff5c3a34u, 480, 272, 0 };
    sceGuDrawArray(GU_SPRITES, GU_COLOR_8888 | GU_VERTEX_16BIT | GU_TRANSFORM_2D, 2, 0, g);
    sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0);
    sceGuSetAllStatus(st);
}
static void draw_tiles(float cx, float cy, float ang) {
    pilih_tampak(cx, cy);
    float fx = sinf(ang), fy = cosf(ang), tw = TT * TSC;
    int order[MAXS]; float dd[MAXS]; int n = 0;
    for (int s = 0; s < MAXS; s++) {
        if (sls[s].e < 0) continue;
        TEnt *t = &tle[sls[s].e];
        float dx = ((t->tx + TX0 + 0.5f) * TT - TC[0]) * TSC - cx;
        float dy = ((t->ty + TY0 + 0.5f) * TT - TC[1]) * TSC - cy;
        if (dx * fx + dy * fy < -1.5f * tw && (fabsf(dx) > tw || fabsf(dy) > tw)) continue;
        // buang tile jauh di samping pandangan
        if (fabsf(dx * fy - dy * fx) > dx * fx + dy * fy + 1.5f * tw && (fabsf(dx) > tw || fabsf(dy) > tw)) continue;
        int j = n++;
        while (j > 0 && dd[j - 1] > dx * dx + dy * dy) { dd[j] = dd[j - 1]; order[j] = order[j - 1]; j--; }
        dd[j] = dx * dx + dy * dy; order[j] = s;
    }
    sceGuEnable(GU_CLIP_PLANES); sceGuDisable(GU_CULL_FACE); sceGuDisable(GU_BLEND); sceGuDisable(GU_LIGHTING); sceGuColor(0xffe6dcd2);
    sceGuDisable(GU_TEXTURE_2D); sceGuDisable(GU_ALPHA_TEST);
    int extra = 72000, m[MAXS], first = 1, penuh = 0;
    { /* kabut hanya saat hujan, halus mengikuti lebatnya */
        float lebat = fminf(1.0f, fmaxf(0.0f, hujan_deras));
        if (lebat > 0.01f) { sceGuEnable(GU_FOG); sceGuFog(8.0f * TSC, 450.0f * TSC / lebat, 0x00A89C94); }
        else sceGuDisable(GU_FOG);
    } /* terang_jalan: rata 25% */
    for (int q = 0; q < n; q++) {
        TEnt *t = &tle[sls[order[q]].e];
        m[q] = -1;
        for (int j = 0; j < n; j++) {
            TEnt *u = &tle[sls[order[j]].e];
            if (u->tx == t->tx && u->ty == t->ty && u->lv != t->lv) m[q] = order[j];
        }
        if (t->lv == 3 && m[q] >= 0) m[q] = -2;
        else if (m[q] >= 0) extra -= slot_tri(&sls[m[q]]);
        else if (t->lv == 3) { extra -= slot_tri(&sls[order[q]]); m[q] = -3; }
    }
    for (int q = 0; q < n; q++) {
        if (m[q] == -2) continue;
        Slot *sl = &sls[order[q]];
        int beda = slot_tri(sl) - (m[q] >= 0 ? slot_tri(&sls[m[q]]) : 0);
        if (m[q] != -3) {
            TEnt *te = &tle[sl->e];
            float ex = ((te->tx + TX0 + 0.5f) * TT - TC[0]) * TSC - cx, ey = ((te->ty + TY0 + 0.5f) * TT - TC[1]) * TSC - cy;
            int boleh = te->lv != 0 || (penuh < 6 && ex * fx + ey * fy > -2.0f * tw);
            if (first || (boleh && beda <= extra)) { extra -= beda; if (te->lv == 0) penuh++; }
            else { if (ex * fx + ey * fy >= 0.0f && ex * ex + ey * ey < 2.25f * tw * tw) a_jatah++;
                if (m[q] >= 0) sl = &sls[m[q]]; else continue; }
            first = 0;
        }
        for (unsigned int k = 0; k < sl->np; k++) {
            TPart *p = &sl->p[k];
            if (!p->v || !p->i) continue;
            st_draw++; st_tri += p->ni / 3;
            CTex *tx = cari_tex(sl->tid[k]);
            CTex air;
            if (tx && sl->tid[k] == 0x636c197du) { void *ap = air_px(); if (ap) { air = *tx; air.px = ap; air.w = 64; air.ht = 64; air.f = (tx->f & ~255u) | 36; tx = &air; } }
            if (tx) {
                sceGuEnable(GU_TEXTURE_2D);
                if (tx->f >> 8) sceGuEnable(GU_ALPHA_TEST); else sceGuDisable(GU_ALPHA_TEST);
                sceGuTexMode((tx->f & 255) == 34 ? GU_PSM_DXT1 : GU_PSM_DXT3, 0, 0, 0);
                sceGuTexFunc(GU_TFX_MODULATE, GU_TCC_RGBA);
                sceGuTexImage(0, tx->w, tx->ht, tx->w, tx->px);
            } else {
                sceGuDisable(GU_TEXTURE_2D);
                sceGuDisable(GU_ALPHA_TEST);
            }
            int aspal = kilap_jalan(sl->tid[k]);
            if (aspal) { sceGuEnable(GU_BLEND); sceGuBlendFunc(GU_ADD, GU_FIX, GU_FIX, 130u * 0x010101u, 0); } /* aspal gelap */
            else sceGuDisable(GU_BLEND);
            gambar_bagian(p);
            if (aspal) pantul_aspal(p);
        }
    }
    sceGuDisable(GU_BLEND); sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0);
}


typedef struct { int e; unsigned int ni; const void *v; float *b; } Kotak;
static Kotak kk[MAXS][256];
static const float *kotak(int s, unsigned int k) {
    TPart *p = &sls[s].p[k]; Kotak *c = &kk[s][k];
    if (c->b && c->e == sls[s].e && c->v == p->v && c->ni == p->ni) return c->b;
    free(c->b); c->b = (float *)malloc((p->ni / 96 + 2) * 6 * sizeof(float));
    if (!c->b) return 0;
    c->e = sls[s].e; c->v = p->v; c->ni = p->ni;
    for (unsigned int i = 0; i < p->ni; i++) {
        float *q = c->b + i / 96 * 6; const TVtx *t = &p->v[p->i[i]];
        if (i % 96 == 0) { q[0] = q[1] = t->x; q[2] = q[3] = t->y; q[4] = q[5] = t->z; }
        if (t->x < q[0]) q[0] = t->x; if (t->x > q[1]) q[1] = t->x;
        if (t->y < q[2]) q[2] = t->y; if (t->y > q[3]) q[3] = t->y;
        if (t->z < q[4]) q[4] = t->z; if (t->z > q[5]) q[5] = t->z;
    }
    { float *w = c->b + (p->ni / 96 + 1) * 6; w[0] = w[2] = 1e30f; w[1] = w[3] = -1e30f;
      for (unsigned int j = 0; j < (p->ni + 95) / 96; j++) { const float *q = c->b + j * 6;
          w[0] = fminf(w[0], q[0]); w[1] = fmaxf(w[1], q[1]); w[2] = fminf(w[2], q[2]); w[3] = fmaxf(w[3], q[3]); } }
    return c->b;
}

/* segitiga pemandangan jauh tidak ikut tabrakan */
static int panorama(const TPart *p, unsigned int i) {
    for (unsigned int j = 0; j < p->nl; j++)
        if (i >= p->l[j].a && i < p->l[j].a + p->l[j].n) return p->l[j].g & 0x8000;
    return 0;
}
static int daun(unsigned int h);
static void tanah(float x, float y, float *z) {
    float tw = TT * TSC, bawah = -1e30f, atas = 1e30f, batas = *z + 1.0f * TSC;
    for (int s = 0; s < MAXS; s++) {
        if (sls[s].e < 0) continue;
        TEnt *t = &tle[sls[s].e];
        if (t->lv != 0) continue;
        if (fabsf(((t->tx + TX0 + 0.5f) * TT - TC[0]) * TSC - x) > 0.8f * tw) continue;
        if (fabsf(((t->ty + TY0 + 0.5f) * TT - TC[1]) * TSC - y) > 0.8f * tw) continue;
        for (unsigned int k = 0; k < sls[s].np; k++) {
            if (daun(sls[s].tid[k])) continue;
            TPart *p = &sls[s].p[k];
            const float *kb = kotak(s, k);
            if (kb) { const float *w = kb + (p->ni / 96 + 1) * 6; if (w[0] > x || w[1] < x || w[2] > y || w[3] < y) continue; }
for (unsigned int i = 0; i + 2 < p->ni; i += 3) {
 if (kb && i % 96 == 0) { const float *q = kb + i / 96 * 6; if (q[0] > x || q[1] < x || q[2] > y || q[3] < y) { i += 93; continue; } }
                TVtx *a = &p->v[p->i[i]], *b = &p->v[p->i[i + 1]], *c = &p->v[p->i[i + 2]];
                if ((a->x > x && b->x > x && c->x > x) || (a->x < x && b->x < x && c->x < x)) continue;
                if ((a->y > y && b->y > y && c->y > y) || (a->y < y && b->y < y && c->y < y)) continue;
                if (panorama(p, i)) continue;
                float d = (b->y - c->y) * (a->x - c->x) + (c->x - b->x) * (a->y - c->y);
                if (fabsf(d) < 1e-7f) continue;
                float u = ((b->y - c->y) * (x - c->x) + (c->x - b->x) * (y - c->y)) / d;
                float v = ((c->y - a->y) * (x - c->x) + (a->x - c->x) * (y - c->y)) / d;
                if (u < -0.001f || v < -0.001f || u + v > 1.001f) continue;
                float h = u * a->z + v * b->z + (1.0f - u - v) * c->z;
                if (h <= batas) { if (h > bawah) bawah = h; }
                else if (h < atas) atas = h;
            }
        }
    }
    if (bawah > -1e29f) *z = bawah;
    else if (atas < *z + 10.0f * TSC) *z = atas;
}

#include <stdio.h>
static float gr[12000][5]; static int ngr = -1;
static int ada_atap(float x, float y, float z) {
    float tw = TT * TSC;
    for (int s = 0; s < MAXS; s++) {
        if (sls[s].e < 0) continue;
        TEnt *t = &tle[sls[s].e];
        if (t->lv != 0) continue;
        if (fabsf(((t->tx + TX0 + 0.5f) * TT - TC[0]) * TSC - x) > 0.8f * tw) continue;
        if (fabsf(((t->ty + TY0 + 0.5f) * TT - TC[1]) * TSC - y) > 0.8f * tw) continue;
        for (unsigned int k = 0; k < sls[s].np; k++) {
            if (daun(sls[s].tid[k])) continue;
            TPart *p = &sls[s].p[k];
            const float *kb = kotak(s, k);
            for (unsigned int i = 0; i + 2 < p->ni; i += 3) {
                if (kb && i % 96 == 0) { const float *q = kb + i / 96 * 6; if (q[0] > x || q[1] < x || q[2] > y || q[3] < y || q[5] < z + 2.0f * TSC) { i += 93; continue; } }
                TVtx *a = &p->v[p->i[i]], *b = &p->v[p->i[i + 1]], *c = &p->v[p->i[i + 2]];
                if (panorama(p, i)) continue;
                float d = (b->y - c->y) * (a->x - c->x) + (c->x - b->x) * (a->y - c->y);
                if (fabsf(d) < 1e-7f) continue;
                float u = ((b->y - c->y) * (x - c->x) + (c->x - b->x) * (y - c->y)) / d;
                float v = ((c->y - a->y) * (x - c->x) + (a->x - c->x) * (y - c->y)) / d;
                if (u < -0.001f || v < -0.001f || u + v > 1.001f) continue;
                float h = u * a->z + v * b->z + (1.0f - u - v) * c->z;
                if (h > z + 2.0f * TSC && h < z + 30.0f * TSC) return 1;
            }
        }
    }
    return 0;
}
static int kena_barrier(float x, float y, float z, float dx, float dy, float lx, float ly) {
    if (ngr < 0) {
        ngr = 0; unsigned int hd[2];
        FILE *f = fopen("tiles/garis.bin", "rb");
        if (f) {
            if (fread(hd, 4, 2, f) == 2 && hd[1] <= 12000) ngr = fread(gr, 20, hd[1], f);
            fclose(f);
        }
    }
    float r = fabsf(dx) + fabsf(dy) + fabsf(lx) + fabsf(ly);
    for (int i = 0; i < ngr; i++) {
        const float *g = gr[i];
        if ((g[0] > x + r && g[2] > x + r) || (g[0] < x - r && g[2] < x - r)) continue;
        if ((g[1] > y + r && g[3] > y + r) || (g[1] < y - r && g[3] < y - r)) continue;
        if (fabsf(g[4] - z) > 4.0f * TSC) continue;
        float ex = g[2] - g[0], ey = g[3] - g[1], D = dx * ey - dy * ex;
        if (fabsf(D) < 1e-9f) continue;
        for (int j = -1; j <= 1; j++) {
            float wx = g[0] - x - j * lx, wy = g[1] - y - j * ly;
            float t = (wx * ey - wy * ex) / D, u = (wx * dy - wy * dx) / D;
            if (t >= 0.0f && t <= 1.0f && u >= 0.0f && u <= 1.0f) return 1;
        }
    }
    return 0;
}

#include <stdlib.h>
static int dd[5]; static unsigned int *dda = NULL; static short *ddr = NULL; static int ddok = -1;
static void muat_dinding(void) {
    ddok = 0; char m[4]; FILE *f = fopen("tiles/dinding.bin", "rb"); if (!f) return;
    if (fread(m, 1, 4, f) == 4 && fread(dd, 4, 5, f) == 5) {
        int nc = dd[2] * dd[3];
        dda = (unsigned int *)malloc((nc + 1) * 4); ddr = (short *)malloc(dd[4] * 12);
        if (dda && ddr && fread(dda, 4, nc + 1, f) == (size_t)(nc + 1) && fread(ddr, 12, dd[4], f) == (size_t)dd[4]) ddok = 1;
    }
    fclose(f);
}
static int kena_dinding(float x, float y, float z, float dx, float dy, float lx, float ly) {
    if (ddok < 0) muat_dinding();
    if (!ddok) return 0;
    float k = 0.25f * TSC, r = fabsf(dx) + fabsf(dy) + fabsf(lx) + fabsf(ly);
    int ax = (int)(((x - r) / k - dd[0]) / 200.0f), bx = (int)(((x + r) / k - dd[0]) / 200.0f);
    int ay = (int)(((y - r) / k - dd[1]) / 200.0f), by = (int)(((y + r) / k - dd[1]) / 200.0f);
    if (ax < 0) ax = 0;
    if (ay < 0) ay = 0;
    if (bx >= dd[2]) bx = dd[2] - 1;
    if (by >= dd[3]) by = dd[3] - 1;
    for (int cy = ay; cy <= by; cy++) for (int cx = ax; cx <= bx; cx++) {
        int c = cy * dd[2] + cx;
        for (unsigned int i = dda[c]; i < dda[c + 1]; i++) {
            const short *s = ddr + i * 6;
            if (z < s[4] * k - 0.3f * TSC || z > s[5] * k + 0.3f * TSC) continue;
            float gx = s[0] * k, gy = s[1] * k, ex = s[2] * k - gx, ey = s[3] * k - gy, D = dx * ey - dy * ex;
            if (fabsf(D) < 1e-9f) continue;
            for (int j = -1; j <= 1; j++) {
                float wx = gx - x - j * lx, wy = gy - y - j * ly;
                float t = (wx * ey - wy * ex) / D, u = (wx * dy - wy * dx) / D;
                if (t >= 0.0f && t <= 1.0f && u >= 0.0f && u <= 1.0f) return 1;
            }
        }
    }
    return 0;
}
/* tekstur daun: tembus */
static int daun(unsigned int h) {
    static const unsigned int J[] = { 0x1b73b00bu, 0x149bb535u, 0x49e9b8deu, 0x520a6429u, 0x6c7945eau, 0x8b8d2166u, 0x8b8dadc7u, 0x8b8e3a28u, 0x8b8fe06fu, 0xa2d37f55u, 0xc6cfe4deu, 0xc874ac8fu, 0xd12e028au, 0xd65417bfu, 0xd7cb1758u, 0xdbf97a3du };
    for (unsigned int i = 0; i < sizeof J / sizeof J[0]; i++) if (J[i] == h) return 1;
    return 0;
}
static int tabrak(float x, float y, float z, float dx, float dy, float lx, float ly) {
    if (kena_barrier(x, y, z, dx, dy, lx, ly)) return 1;
    if (kena_dinding(x, y, z, dx, dy, lx, ly)) return 1;
    float tw = TT * TSC, r = fabsf(dx) + fabsf(dy) + fabsf(lx) + fabsf(ly);
    for (int s = 0; s < MAXS; s++) {
        if (sls[s].e < 0) continue;
        TEnt *t = &tle[sls[s].e];
        if (t->lv != 0) continue;
        if (fabsf(((t->tx + TX0 + 0.5f) * TT - TC[0]) * TSC - x) > 0.8f * tw) continue;
        if (fabsf(((t->ty + TY0 + 0.5f) * TT - TC[1]) * TSC - y) > 0.8f * tw) continue;
        for (unsigned int k = 0; k < sls[s].np; k++) {
            if (daun(sls[s].tid[k])) continue;
            TPart *p = &sls[s].p[k];
            const float *kb = kotak(s, k);
for (unsigned int i = 0; i + 2 < p->ni; i += 3) {
 if (kb && i % 96 == 0) { const float *q = kb + i / 96 * 6; if (q[0] > x + r || q[1] < x - r || q[2] > y + r || q[3] < y - r || q[4] > z + 0.3f * TSC || q[5] < z - 0.3f * TSC) { i += 93; continue; } }
                TVtx *a = &p->v[p->i[i]], *b = &p->v[p->i[i + 1]], *c = &p->v[p->i[i + 2]];
                if ((a->x > x + r && b->x > x + r && c->x > x + r) || (a->x < x - r && b->x < x - r && c->x < x - r)) continue;
                if ((a->y > y + r && b->y > y + r && c->y > y + r) || (a->y < y - r && b->y < y - r && c->y < y - r)) continue;
                if ((a->z > z + 0.3f * TSC && b->z > z + 0.3f * TSC && c->z > z + 0.3f * TSC) || (a->z < z - 0.3f * TSC && b->z < z - 0.3f * TSC && c->z < z - 0.3f * TSC)) continue;
                float ax = b->x - a->x, ay = b->y - a->y, az = b->z - a->z;
                float bx = c->x - a->x, by = c->y - a->y, bz = c->z - a->z;
                float nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx;
                if (panorama(p, i)) continue;
                if (nz * nz > 0.25f * (nx * nx + ny * ny + nz * nz)) continue;
                float qx = dy * bz, qy = -dx * bz, qz = dx * by - dy * bx;
                float det = ax * qx + ay * qy + az * qz;
                if (fabsf(det) < 1e-9f) continue;
                for (int n = 0; n < 9; n++) { int j = n % 3 - 1;
                    float ox = x + j * lx - a->x, oy = y + j * ly - a->y, oz = z + (n / 3 - 1) * 0.3f * TSC - a->z;
                    float u = (ox * qx + oy * qy + oz * qz) / det;
                    if (u < 0.0f || u > 1.0f) continue;
                    float wx = oy * az - oz * ay, wy = oz * ax - ox * az, wz = ox * ay - oy * ax;
                    float v = (dx * wx + dy * wy) / det;
                    if (v < 0.0f || u + v > 1.0f) continue;
                    float h = (bx * wx + by * wy + bz * wz) / det;
                    if (h >= 0.0f && h <= 1.0f) return 1;
                }
            }
        }
    }
    return 0;
}

static int moncong(float x, float y, float z, float ang, float arah, float jauh) {
    float fx = sinf(ang) * arah, fy = cosf(ang) * arah, rx = cosf(ang) * 0.9f * TSC, ry = -sinf(ang) * 0.9f * TSC, p = jauh - 0.5f * TSC;
    int m = 0;
    if (tabrak(x - rx * 0.75f, y - ry * 0.75f, z, fx * p, fy * p, rx * 0.25f, ry * 0.25f)) m |= 1;
    if (tabrak(x, y, z, fx * jauh, fy * jauh, rx * 0.25f, ry * 0.25f)) m |= 2;
    if (tabrak(x + rx * 0.75f, y + ry * 0.75f, z, fx * p, fy * p, rx * 0.25f, ry * 0.25f)) m |= 4;
    return m;
}

static float jarak(float x, float y, float z, float fx, float fy, float maks) {
    if (!tabrak(x, y, z, fx * maks, fy * maks, 0.0f, 0.0f)) return -1.0f;
    float lo = 0.0f, hi = maks;
    for (int i = 0; i < 7; i++) {
        float t = (lo + hi) * 0.5f;
        if (tabrak(x, y, z, fx * t, fy * t, 0.0f, 0.0f)) hi = t; else lo = t;
    }
    return hi;
}

static int lurus(float x, float y, float z, float ang, float arah, float jauh) {
    float fx = sinf(ang) * arah, fy = cosf(ang) * arah, rx = cosf(ang) * 0.6f * TSC, ry = -sinf(ang) * 0.6f * TSC;
    float l = jarak(x - rx, y - ry, z, fx, fy, jauh * 2.0f), r = jarak(x + rx, y + ry, z, fx, fy, jauh * 2.0f);
    return l >= 0.0f && r >= 0.0f && fabsf(l - r) < 0.47f * 1.2f * TSC;
}

typedef struct { unsigned int m; float mt[9], p[3], r, z0, z1; } BRec;
typedef struct { BRec a; float x, y, z, vx, vy, vz, yaw, tum, wt, hp; int kena, kls; float gx, gy, ux, uy, pj; } Benda;
typedef struct { unsigned int np; TPart *p; unsigned int *tid; } BMod;
static BMod *bm; static Benda *bd; static unsigned int nbm = 0, nbd = 0;
static int besar(const BRec *a) { return a->r > 2.5f * TSC || a->z1 - a->z0 > 6.0f * TSC; }
static int tiang(const BRec *a) { float t = (a->z1 - a->z0) / TSC; return t > 7.0f && t < 13.0f; }
static void tegak(Benda *b) { b->x = b->a.p[0]; b->y = b->a.p[1]; b->z = b->a.p[2]; b->tum = b->yaw = 0.0f; b->kena = 0; b->hp = 0.0f; }
static void garis(Benda *b) {
    const float *t = b->a.mt; BMod *md = &bm[b->a.m];
    float sx = 0.0f, sy = 0.0f, xx = 0.0f, yy = 0.0f, xy = 0.0f, lo = 1e9f, hi = -1e9f; int n = 0;
    for (int u = 0; u < 2; u++) {
        float mx = n ? sx / n : 0.0f, my = n ? sy / n : 0.0f;
        for (unsigned int q = 0; q < md->np; q++)
            for (unsigned int i = 0; i < md->p[q].nv; i++) {
                const float *v = (const float *)md->p[q].v + i * 6 + 3;
                float x = v[0] * t[0] + v[1] * t[3] + v[2] * t[6], y = v[0] * t[1] + v[1] * t[4] + v[2] * t[7];
                if (!u) { sx += x; sy += y; xx += x * x; yy += y * y; xy += x * y; n++; }
                else { float s = (x - mx) * b->ux + (y - my) * b->uy; if (s < lo) lo = s; if (s > hi) hi = s; }
            }
        if (!n) return;
        if (!u) {
            float a = 0.5f * atan2f(2.0f * (xy - sx * sy / n), (xx - sx * sx / n) - (yy - sy * sy / n));
            b->ux = cosf(a); b->uy = sinf(a);
        }
    }
    b->gx = b->a.p[0] + sx / n + b->ux * 0.5f * (lo + hi);
    b->gy = b->a.p[1] + sy / n + b->uy * 0.5f * (lo + hi);
    b->pj = 0.5f * (hi - lo);
}

static int kena_garis(const Benda *b, float cx, float cy, float fx, float fy) {
    for (int i = 0; i <= 24; i++) {
        float s = b->pj * (i / 12.0f - 1.0f);
        float dx = (b->gx + b->ux * s - cx) / TSC, dy = (b->gy + b->uy * s - cy) / TSC;
        if (fabsf(dx * fx + dy * fy) < 2.4f && fabsf(dx * fy - dy * fx) < 0.95f) return 1;
    }
    return 0;
}

static void muat_benda(void) {
    char pth[300], mg[4]; unsigned int hd[2], h[3];
    snprintf(pth, sizeof pth, "%sbenda.bin", tdir);
    FILE *f = fopen(pth, "rb");
    if (!f) return;
    if (fread(mg, 1, 4, f) != 4 || memcmp(mg, "MWBD", 4) || fread(hd, 4, 2, f) != 2 || hd[0] > 256 || hd[1] > 20000) { fclose(f); return; }
    bm = (BMod *)calloc(hd[0], sizeof(BMod)); bd = (Benda *)calloc(hd[1], sizeof(Benda));
    if (!bm || !bd) { fclose(f); return; }
    for (unsigned int m = 0; m < hd[0]; m++) {
        unsigned int np_ = 0;
        if (fread(&np_, 4, 1, f) != 1 || np_ > 256) { fclose(f); return; }
        bm[m].p = (TPart *)calloc(np_, sizeof(TPart)); bm[m].tid = (unsigned int *)calloc(np_, 4);
        if (!bm[m].p || !bm[m].tid) { fclose(f); return; }
        for (unsigned int k = 0; k < np_; k++) {
            TPart *p = &bm[m].p[k];
            if (fread(h, 4, 3, f) != 3) { fclose(f); return; }
            p->nv = h[0]; p->ni = h[1]; bm[m].tid[k] = h[2];
            p->v = (TVtx *)memalign(16, h[0] * sizeof(TVtx)); p->i = (unsigned short *)memalign(16, (h[1] + 1) * 2);
            if (!p->v || !p->i || fread(p->v, sizeof(TVtx), h[0], f) != h[0] || fread(p->i, 2, h[1] + (h[1] & 1), f) != h[1] + (h[1] & 1)) { fclose(f); return; }
        }
        bm[m].np = np_;
    }
    nbm = hd[0];
    for (unsigned int k = 0; k < hd[1]; k++) {
        if (fread(&bd[nbd].a, sizeof(BRec), 1, f) != 1) break;
        bd[nbd].kls = bd[nbd].a.m >> 16; bd[nbd].a.m &= 0xffff;
        if (bd[nbd].a.m < nbm) { tegak(&bd[nbd]); bd[nbd].pj = 0.0f; if (bd[nbd].kls >= 3 || (bd[nbd].a.r > 1.2f * TSC && bd[nbd].a.z1 - bd[nbd].a.z0 < 4.0f * TSC)) garis(&bd[nbd]); nbd++; }
    }
    fclose(f);
    sceKernelDcacheWritebackAll();
}
static void gerak_benda(float cx, float cy, float kz, float ang, float *laju) {
    float fx = sinf(ang), fy = cosf(ang);
    for (unsigned int k = 0; k < nbd; k++) {
        Benda *b = &bd[k];
        float dx = (b->x - cx) / TSC, dy = (b->y - cy) / TSC;
        if (b->kena && (fabsf(dx) > 300.0f || fabsf(dy) > 300.0f)) { tegak(b); continue; }
        if (b->kena == 0) {
            float v = *laju;
            if (fabsf(dx) > 12.0f || fabsf(dy) > 12.0f || fabsf(v) < 0.5f) continue;
            if (b->z + b->a.z0 > kz + 1.5f * TSC || b->z + b->a.z1 < kz + 0.1f * TSC) continue;
            float lat = dx * fy - dy * fx;
            if (b->pj > 0.0f) {
                if (!kena_garis(b, cx, cy, fx, fy)) continue;
            } else {
                float r = b->a.r / TSC; if (r > 1.2f) r = 1.2f;
                if (fabsf(dx * fx + dy * fy) > 2.4f + r || fabsf(lat) > 0.95f + r) continue;
            }
            float sisi = lat >= 0.0f ? 1.0f : -1.0f;
            if (b->kls == 4) {
                b->kena = 4;
            } else if (b->pj == 0.0f && tiang(&b->a)) {
                b->kena = 1; b->hp = 0.5f * (b->a.z0 + b->a.z1);
                b->vx = fx * v * 0.6f + fy * sisi * 2.0f; b->vy = fy * v * 0.6f - fx * sisi * 2.0f;
                b->vz = 3.5f; b->wt = 2.2f; b->yaw = atan2f(b->vx, -b->vy);
            } else if (b->pj == 0.0f && besar(&b->a)) {
                float arah = v > 0.0f ? 1.0f : -1.0f;
                b->kena = 2; b->wt = 0.4f; b->hp = b->a.z0; b->yaw = atan2f(fx * arah, -fy * arah);
            } else {
                b->kena = 1; b->hp = 0.5f * (b->a.z0 + b->a.z1);
                b->vx = fx * v * 1.15f + fy * sisi * 3.0f; b->vy = fy * v * 1.15f - fx * sisi * 3.0f;
                b->vz = 3.0f + fabsf(v) * 0.1f; b->wt = 4.0f + fabsf(v) * 0.15f; b->yaw = atan2f(b->vx, -b->vy);
            }
            kena_pagar = 1;
            *laju *= b->kls == 2 ? 0.80f : b->kls == 1 ? 0.90f : 0.95f;
        } else if (b->kena == 1) {
            b->vz -= 9.8f / 60.0f;
            b->x += b->vx / 60.0f * TSC; b->y += b->vy / 60.0f * TSC; b->z += b->vz / 60.0f * TSC;
            b->tum += b->wt / 60.0f;
            if (b->z < b->a.p[2] && b->vz < 0.0f) {
                b->z = b->a.p[2]; b->vz *= -0.3f; b->vx *= 0.6f; b->vy *= 0.6f; b->wt *= 0.6f;
                if (b->vz < 1.0f) {
                    float setengah = 0.5f * (b->a.z1 - b->a.z0);
                    b->kena = 3; b->tum = GU_PI / 2.0f;
                    b->z = b->a.p[2] + b->a.z0 + (tiang(&b->a) ? 0.3f * TSC : setengah < b->a.r ? setengah : b->a.r) - b->hp;
                }
            }
        } else if (b->kena == 2) {
            b->wt += 2.5f / 60.0f; b->tum += b->wt / 60.0f;
            if (b->tum >= GU_PI / 2.0f) { b->tum = GU_PI / 2.0f; b->kena = 3; }
        }
    }
}
static void bayang_peta(float cx, float cy, float ang) {
    static int siap = 0, nx, ny; static unsigned int nt; static float ox, oy; static unsigned int *grid; static long texawal; static FILE *f;
    static struct { int c; unsigned char *d; unsigned int pakai; } S[32];
    static struct { int t; unsigned int pakai; } Q[96];
    static unsigned char *tp; static unsigned int pal[16] __attribute__((aligned(16))); static unsigned int no = 0;
    if (!siap) {
        siap = -1;
        char q[300]; snprintf(q, sizeof q, "%sbayang.bin", tdir);
        f = fopen(q, "rb");
        if (!f) return;
        char m[4]; unsigned int h[3]; float o[2];
        if (fread(m, 1, 4, f) != 4 || memcmp(m, "MWBY", 4) || fread(h, 4, 3, f) != 3 || fread(o, 4, 2, f) != 2) return;
        nx = h[0]; ny = h[1]; nt = h[2]; ox = o[0]; oy = o[1];
        grid = (unsigned int *)malloc(nx * ny * 8); tp = (unsigned char *)memalign(16, 96 * 8192);
        if (!grid || !tp || fread(grid, 8, nx * ny, f) != (size_t)(nx * ny)) return;
        texawal = ftell(f);
        for (int i = 0; i < 32; i++) S[i].c = -1;
        for (int i = 0; i < 96; i++) Q[i].t = -1;
        for (int i = 0; i < 16; i++) pal[i] = ((unsigned)(i * 17) << 24) | 0x00191A19;
        sceKernelDcacheWritebackAll();
        siap = 1;
    }
    if (siap != 1) return;
    no++;
    float fx = sinf(ang), fy = cosf(ang);
    int ix = (int)floorf((cx - ox) / 5.0f), iy = (int)floorf((cy - oy) / 5.0f), baru = 0, muat = 0;
    int st = sceGuGetAllStatus();
    sceGuEnable(GU_TEXTURE_2D); sceGuEnable(GU_DEPTH_TEST); sceGuEnable(GU_CLIP_PLANES); sceGuEnable(GU_BLEND);
    sceGuDisable(GU_ALPHA_TEST); sceGuDisable(GU_LIGHTING); sceGuDisable(GU_CULL_FACE);
    sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0);
    sceGuDepthMask(GU_TRUE);
    sceGuClutMode(GU_PSM_8888, 0, 0x0f, 0); sceGuClutLoad(2, pal);
    sceGuTexMode(GU_PSM_T4, 0, 0, 0); sceGuTexFunc(GU_TFX_MODULATE, GU_TCC_RGBA);
    for (int y = iy - 2; y <= iy + 2; y++) for (int x = ix - 2; x <= ix + 2; x++) {
        if (x < 0 || y < 0 || x >= nx || y >= ny) continue;
        int c = y * nx + x;
        unsigned int off = grid[2 * c], sz = grid[2 * c + 1];
        if (!sz) continue;
        if ((ox + (x + 0.5f) * 5.0f - cx) * fx + (oy + (y + 0.5f) * 5.0f - cy) * fy < -5.0f) continue;
        int k = -1;
        for (int i = 0; i < 32; i++) if (S[i].c == c) k = i;
        if (k < 0) {
            if (baru) continue;
            baru = 1;
            k = 0;
            for (int i = 1; i < 32; i++) if (S[i].pakai < S[k].pakai) k = i;
            free(S[k].d); S[k].c = -1;
            S[k].d = (unsigned char *)memalign(16, sz);
            if (!S[k].d || fseek(f, off, SEEK_SET) || fread(S[k].d, 1, sz, f) != sz) continue;
            sceKernelDcacheWritebackRange(S[k].d, sz);
            S[k].c = c;
        }
        S[k].pakai = no;
        unsigned int *g = (unsigned int *)S[k].d, ng = g[0];
        TVtx *v = (TVtx *)(S[k].d + 4 + 8 * ng);
        for (unsigned int q = 0; q < ng; q++) {
            int t = g[1 + 2 * q]; unsigned int n = g[2 + 2 * q];
            int j = -1;
            for (int i = 0; i < 96; i++) if (Q[i].t == t) j = i;
            if (j < 0 && muat < 2) {
                int l = 0;
                for (int i = 1; i < 96; i++) if (Q[i].pakai < Q[l].pakai) l = i;
                if (Q[l].pakai != no && !fseek(f, texawal + (long)t * 8192, SEEK_SET) && fread(tp + l * 8192, 1, 8192, f) == 8192) {
                    sceKernelDcacheWritebackRange(tp + l * 8192, 8192); Q[l].t = t; j = l; muat++;
                }
            }
            if (j >= 0) {
                Q[j].pakai = no;
                sceGuTexImage(0, 128, 128, 128, tp + j * 8192); sceGuTexFlush();
                st_draw++; st_tri += n / 3;
                sceGumDrawArray(GU_TRIANGLES, GU_TEXTURE_32BITF | GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_3D, n, 0, v);
            }
            v += n;
        }
    }
    sceGuDepthMask(GU_FALSE);
    sceGuSetAllStatus(st);
}
static void draw_benda(float cx, float cy, float ang, ScePspFVector3 mata) {
    float fx = sinf(ang), fy = cosf(ang);
    sceGuDisable(GU_LIGHTING);
    for (unsigned int k = 0; k < nbd; k++) {
        Benda *b = &bd[k];
        float dx = b->x - cx, dy = b->y - cy, jauh = besar(&b->a) ? 20.0f : 7.5f;
        if (b->kena == 4) continue;
        if (fabsf(dx) > jauh || fabsf(dy) > jauh || dx * fx + dy * fy < -1.0f) continue;
        const float *t = b->a.mt;
        ScePspFMatrix4 mm = { { t[0], t[1], t[2], 0.0f }, { t[3], t[4], t[5], 0.0f }, { t[6], t[7], t[8], 0.0f }, { 0.0f, 0.0f, 0.0f, 1.0f } };
        ScePspFVector3 pos = { b->x - mata.x, b->y - mata.y, b->z - mata.z + b->hp }, turun = { 0.0f, 0.0f, -b->hp };
        sceGumLoadIdentity();
        sceGumTranslate(&pos);
        if (b->kena) { sceGumRotateZ(b->yaw); sceGumRotateX(b->tum); sceGumRotateZ(-b->yaw); }
        sceGumTranslate(&turun);
        sceGumMultMatrix(&mm);
        BMod *md = &bm[b->a.m];
        for (unsigned int q = 0; q < md->np; q++) {
            TPart *p = &md->p[q];
            CTex *tx = cari_tex(md->tid[q]);
            st_draw++; st_tri += p->ni / 3;
            if (tx) {
                sceGuEnable(GU_TEXTURE_2D);
                if (tx->f >> 8) sceGuEnable(GU_ALPHA_TEST); else sceGuDisable(GU_ALPHA_TEST);
                sceGuTexMode((tx->f & 255) == 34 ? GU_PSM_DXT1 : GU_PSM_DXT3, 0, 0, 0);
                sceGuTexFunc(GU_TFX_MODULATE, GU_TCC_RGBA);
                sceGuTexImage(0, tx->w, tx->ht, tx->w, tx->px);
            } else { sceGuDisable(GU_TEXTURE_2D); sceGuDisable(GU_ALPHA_TEST); }
            sceGumDrawArray(GU_TRIANGLES, GU_TEXTURE_32BITF | GU_COLOR_8888 | GU_VERTEX_32BITF | GU_INDEX_16BIT | GU_TRANSFORM_3D, p->ni, p->i, p->v);
        }
    }
    sceGumLoadIdentity();
}

static int exit_cb(int a, int b, void *c) { sceKernelExitGame(); return 0; }
static int cb_thread(SceSize args, void *argp) {
    int id = sceKernelCreateCallback("exit", exit_cb, NULL);
    sceKernelRegisterExitCallback(id);
    sceKernelSleepThreadCB();
    return 0;
}

static float roda_setir = 0.0f;
static float licin = 0.0f; static int selip_hujan = 0; /* jalan licin saat hujan; buatan sendiri */
/* bekas roda + asap saat roda selip; tekstur asli (ban.bin), perilaku buatan sendiri */
typedef struct { float u, v; unsigned int c; float x, y, z; } BV;
static void ban(unsigned int tb, float cx, float cy, float kz, float ang, float laju, float udara, ScePspFVector3 m) {
    static unsigned char __attribute__((aligned(16))) skid[64 * 32 * 4], asap[32 * 32 * 4];
    static int ada = -1, sisa = 0, nj = 0, na = 0, fr = 0, sambung = 0;
    static float jj[256][2][2][3], ju[256][2], as[48][3], lalu[2][3], panjang = 0.0f, kuat[48];
    static int jl[256], al[48];
    if (ada < 0) {
        ada = 0; FILE *f = fopen("ban.bin", "rb");
        if (f) { char mg[4]; ada = fread(mg, 1, 4, f) == 4 && !memcmp(mg, "MWBN", 4) && fread(skid, 1, sizeof skid, f) == sizeof skid && fread(asap, 1, sizeof asap, f) == sizeof asap; fclose(f); sceKernelDcacheWritebackAll(); }
        for (int i = 0; i < 256; i++) jl[i] = -100000;
        for (int i = 0; i < 48; i++) al[i] = -100000;
    }
    fr++;
    int gas = (tb & PSP_CTRL_CROSS) && !(tb & (PSP_CTRL_SQUARE | PSP_CTRL_RTRIGGER)) && udara <= 0.0f;
    sisa = gas && laju > -0.5f && laju < 13.9f + 8.3f * licin; /* hujan: selip sampai 80 km/jam */ /* roda selip selama digas di bawah 50 km/jam */
    selip_k += fmaxf(-0.05f, fminf(0.15f, (sisa > 0 ? 1.0f : 0.0f) - selip_k));
    if (!ada) return;
    float fx = sinf(ang), fy = cosf(ang);
    float rd[2][3];
    for (int w = 0; w < 2; w++) {
        float ly = w ? -ban_by : ban_by;
        rd[w][0] = cx + (ban_bx * fx - ly * fy) * TSC; rd[w][1] = cy + (ban_bx * fy + ly * fx) * TSC;
        rd[w][2] = kz; tanah(rd[w][0], rd[w][1], &rd[w][2]);
        if (fabsf(rd[w][2] - kz) > 0.8f * TSC) rd[w][2] = kz;
    }
    int putar = (tb & PSP_CTRL_RTRIGGER) && laju > 1.5f && laju < 13.9f && fabsf(roda_setir) > 0.3f;
    int rem = (tb & PSP_CTRL_RTRIGGER) && (laju > 8.0f || putar) && udara <= 0.0f; /* rem tangan: bekas ban, asap sedikit */
    if (sisa > 0 || rem || (selip_hujan && udara <= 0.0f)) {
        float dx = rd[0][0] - lalu[0][0], dy = rd[0][1] - lalu[0][1], d = sqrtf(dx * dx + dy * dy) / TSC;
        if (!sambung || d > 6.0f) { memcpy(lalu, rd, sizeof lalu); sambung = 1; }
        else if (d > 0.25f) {
            for (int w = 0; w < 2; w++) for (int e = 0; e < 2; e++) {
                const float *t = e ? rd[w] : lalu[w];
                for (int sd = 0; sd < 2; sd++) {
                    float l = (sd ? -0.13f : 0.13f) * TSC;
                    jj[nj + w][e][sd][0] = t[0] - fy * l; jj[nj + w][e][sd][1] = t[1] + fx * l; jj[nj + w][e][sd][2] = t[2] + 0.04f * TSC;
                }
            }
            for (int w = 0; w < 2; w++) { ju[nj + w][0] = panjang; ju[nj + w][1] = panjang + d * 0.8f; jl[nj + w] = fr; }
            panjang = fmodf(panjang + d * 0.8f, 16.0f); nj = (nj + 2) % 256; memcpy(lalu, rd, sizeof lalu);
        }
        if (fr % (rem && !putar ? 6 : 3) == 0) for (int w = 0; w < 2; w++) { memcpy(as[na], rd[w], sizeof as[0]); al[na] = fr; kuat[na] = rem && !putar ? 22.0f : 38.0f; na = (na + 1) % 48; }
    } else sambung = 0;
    static float kab = 0.0f; /* kabut hujan 0..1: muncul dan hilang bertahap */
    { int ada_kabut = hujan_deras > 0.4f && hujan_teduh < 0.5f && fabsf(laju) > 2.8f && udara <= 0.0f;
      kab += fmaxf(-0.03f, fminf(0.02f, (ada_kabut ? 1.0f : 0.0f) - kab)); }
    int st = sceGuGetAllStatus();
    sceGumMatrixMode(GU_MODEL); sceGumPushMatrix(); sceGumLoadIdentity(); sceGumUpdateMatrix();
    sceGuEnable(GU_TEXTURE_2D); sceGuEnable(GU_DEPTH_TEST); sceGuEnable(GU_CLIP_PLANES); sceGuEnable(GU_BLEND);
    sceGuDisable(GU_LIGHTING); sceGuDisable(GU_ALPHA_TEST); sceGuDisable(GU_CULL_FACE); sceGuDisable(GU_FOG);
    sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0); sceGuDepthMask(GU_TRUE);
    sceGuTexMode(GU_PSM_8888, 0, 0, 0); sceGuTexFunc(GU_TFX_MODULATE, GU_TCC_RGBA); sceGuTexFilter(GU_LINEAR, GU_LINEAR);
    sceGuTexWrap(GU_REPEAT, GU_REPEAT); sceGuTexScale(1.0f, 1.0f); sceGuTexOffset(0.0f, 0.0f); sceGuTexMapMode(GU_TEXTURE_COORDS, 0, 0);
    BV *v = (BV *)sceGuGetMemory(256 * 6 * sizeof(BV)), *o = v;
    for (int i = 0; i < 256; i++) {
        int umur = fr - jl[i]; if (umur >= 300) continue;
        unsigned int c = ((unsigned int)(220.0f * fminf(1.0f, (300 - umur) / 120.0f)) << 24) | 0xffffff;
        BV q[4];
        for (int e = 0; e < 2; e++) for (int sd = 0; sd < 2; sd++) { const float *t = jj[i][e][sd]; q[e * 2 + sd] = (BV){ ju[i][e], (float)sd, c, t[0] - m.x, t[1] - m.y, t[2] - m.z }; }
        *o++ = q[0]; *o++ = q[1]; *o++ = q[2]; *o++ = q[2]; *o++ = q[1]; *o++ = q[3];
    }
    const int F = GU_TEXTURE_32BITF | GU_COLOR_8888 | GU_VERTEX_32BITF | GU_TRANSFORM_3D;
    if (o > v) { sceGuTexImage(0, 64, 32, 64, skid); sceGuTexFlush(); sceGumDrawArray(GU_TRIANGLES, F, o - v, 0, v); }
    v = (BV *)sceGuGetMemory(80 * 6 * sizeof(BV)); o = v;
    float rx = cosf(kp_arah), ry = -sinf(kp_arah);
    for (int k = 0; k < 48; k++) {
        int i = (na + k) % 48, umur = fr - al[i]; if (umur >= 24) continue;
        float t = umur / 24.0f, r = (0.25f + 0.6f * t) * TSC;
        float x = as[i][0] - m.x, y = as[i][1] - m.y, z = as[i][2] + (0.2f + 0.7f * t) * TSC - m.z;
        unsigned int c = ((unsigned int)(kuat[i] * (1.0f - t)) << 24) | 0xffffff; /* asap tipis */
        BV a = { 0, 0, c, x - rx * r, y - ry * r, z + r }, b = { 1, 0, c, x + rx * r, y + ry * r, z + r },
           e = { 0, 1, c, x - rx * r, y - ry * r, z - r }, g = { 1, 1, c, x + rx * r, y + ry * r, z - r };
        *o++ = a; *o++ = b; *o++ = e; *o++ = e; *o++ = b; *o++ = g;
    }
    /* kabut hujan: rupa asap awal akselerasi, menempel di roda pada laju berapa pun */
    float zd[2] = { 0.0f, 0.0f }; /* tinggi tanah di roda depan */
    if (kab > 0.01f) for (int w = 0; w < 2; w++) { float j = (ban_dx - ban_bx) * TSC; zd[w] = rd[w][2]; tanah(rd[w][0] + fx * j, rd[w][1] + fy * j, &zd[w]); if (fabsf(zd[w] - rd[w][2]) > 0.8f * TSC) zd[w] = rd[w][2]; }
    if (kab > 0.01f) for (int k = 0; k < 32; k++) { /* 16 roda belakang, 16 roda depan */
        int w = k & 1, umur = (fr + (k >> 1) * 3) % 24;
        float t = umur / 24.0f, r = (0.25f + 0.6f * t) * TSC, blk = umur * 0.06f * (laju < 0.0f ? -TSC : TSC);
        float maju = k >= 16 ? (ban_dx - ban_bx) * TSC : 0.0f; /* geser ke roda depan */
        float x = rd[w][0] + fx * (maju - blk) - m.x, y = rd[w][1] + fy * (maju - blk) - m.y, z = (k >= 16 ? zd[w] : rd[w][2]) + (0.2f + 0.7f * t) * TSC - m.z;
        unsigned int c = ((unsigned int)(38.0f * kab * (1.0f - t)) << 24) | 0xffffff;
        BV a = { 0, 0, c, x - rx * r, y - ry * r, z + r }, b = { 1, 0, c, x + rx * r, y + ry * r, z + r },
           e = { 0, 1, c, x - rx * r, y - ry * r, z - r }, g = { 1, 1, c, x + rx * r, y + ry * r, z - r };
        *o++ = a; *o++ = b; *o++ = e; *o++ = e; *o++ = b; *o++ = g;
    }
    if (o > v) { sceGuTexImage(0, 32, 32, 32, asap); sceGuTexFlush(); sceGumDrawArray(GU_TRIANGLES, F, o - v, 0, v); }
    sceGumPopMatrix(); sceGumUpdateMatrix();
    sceGuDepthMask(GU_FALSE); sceGuSetAllStatus(st);
}
static void roda_depan(const void *v, const unsigned short *ix, unsigned int nh, const ScePspFVector3 *pr, float putar, float belok) {
    const float *f = (const float *)v;
    for (int s = 0; s < 2; s++) {
        unsigned short *b = (unsigned short *)sceGuGetMemory(nh * 2); unsigned int n = 0; float a = 1e9f, z = -1e9f;
        for (unsigned int i = 0; i + 2 < nh; i += 3) {
            if ((f[ix[i] * 8 + 6] < 0.0f) != s) continue;
            for (int j = 0; j < 3; j++) { float y = f[ix[i + j] * 8 + 6]; a = fminf(a, y); z = fmaxf(z, y); b[n++] = ix[i + j]; }
        }
        if (!n) continue;
        ScePspFVector3 c = { pr->x, (a + z) * 0.5f, pr->z }, m = { -c.x, -c.y, -c.z };
        sceGumPushMatrix(); sceGumTranslate(&c); sceGumRotateZ(-belok); sceGumRotateY(putar); sceGumTranslate(&m);
        sceGumDrawArray(GU_TRIANGLES, GU_TEXTURE_32BITF | GU_NORMAL_32BITF | GU_VERTEX_32BITF | GU_INDEX_16BIT | GU_TRANSFORM_3D, n, b, v);
        sceGumPopMatrix();
    }
}
static void gambar_roda(unsigned int k, float laju) {
    static unsigned short *ri[4]; static int rn[4], siap = 0; static ScePspFVector3 pus[4]; static float putar = 0.0f;
    if (!siap) {
        float lo[4][3], hi[4][3];
        for (int w = 0; w < 4; w++) {
            ri[w] = (unsigned short *)memalign(16, parts[k].ni * 2); rn[w] = 0;
            if (!ri[w]) return;
            for (int a = 0; a < 3; a++) { lo[w][a] = 1e9f; hi[w][a] = -1e9f; }
        }
        for (unsigned int q = 0; q + 2 < parts[k].ni; q += 3) {
            unsigned short *t = parts[k].i + q;
            float x = 0.0f, y = 0.0f;
            for (int e = 0; e < 3; e++) { x += parts[k].v[t[e]].x / 3.0f; y += parts[k].v[t[e]].y / 3.0f; }
            int w = (x > 0.235f * TSC ? 0 : 2) + (y > 0.0f ? 0 : 1);
            for (int e = 0; e < 3; e++) {
                Vtx *v = &parts[k].v[t[e]];
                float c[3] = { v->x, v->y, v->z };
                for (int a = 0; a < 3; a++) { if (c[a] < lo[w][a]) lo[w][a] = c[a]; if (c[a] > hi[w][a]) hi[w][a] = c[a]; }
                ri[w][rn[w]++] = t[e];
            }
        }
        for (int w = 0; w < 4; w++) pus[w] = (ScePspFVector3){ (lo[w][0] + hi[w][0]) / 2, (lo[w][1] + hi[w][1]) / 2, (lo[w][2] + hi[w][2]) / 2 };
        if (rn[2] && rn[3]) { ban_bx = pus[2].x / 0.05f; ban_dx = pus[0].x / 0.05f; ban_by = fabsf(pus[2].y - pus[3].y) / 0.1f; }
        sceKernelDcacheWritebackAll();
        siap = 1;
    }
    /* dibatasi per frame agar roda tidak tampak mundur saat ngebut */
    putar = fmodf(putar + fmaxf(-0.5f, fminf(0.5f, laju / 30.0f / 0.343f)), 6.2831853f);
    for (int w = 0; w < 4; w++) {
        if (!rn[w]) continue;
        ScePspFVector3 balik = { -pus[w].x, -pus[w].y, -pus[w].z };
        sceGumMatrixMode(GU_MODEL); sceGumPushMatrix();
        sceGumTranslate(&pus[w]);
        if (w < 2) sceGumRotateZ(-0.45f * roda_setir);
        sceGumRotateY(putar);
        sceGumTranslate(&balik);
        sceGumDrawArray(GU_TRIANGLES, GU_TEXTURE_32BITF | GU_NORMAL_32BITF | GU_VERTEX_32BITF | GU_INDEX_16BIT | GU_TRANSFORM_3D, rn[w], ri[w], parts[k].v);
        sceGumPopMatrix();
    }
}
/* traffic tahap 1: satu taksi diam (taksi.bin, takstex.bin) */
static Part tkp[12]; static Tex tkt[16]; static unsigned int tknp = 0, tknt = 0;
static float tkx, tky, tkz = 3.452f, tka = -82.66f, tkvx = 0.0f, tkvy = 0.0f, tkw = 0.0f, tkr = 0.0f; /* tkr: poros ayun (m, ke depan taksi) */
/* taksi berjalan di jalan asli (rn.bin); laju dan aturan belok buatan sendiri */
static unsigned char *rn = 0, *rn_t, *rn_p, *rn_r; static int rn_nt, rn_nr;
static int js = -1, jd = 0, jl = 0, henti = 0, ganggu = 0; static float jt = 0, ex = 0, ey = 0, hx = 0, hy = 1;
typedef struct { unsigned short n[2], len; short road, idx; unsigned short fl, el, sl; signed char eh[3], sh[3]; } Ruas;
static void rn_ruas(int i, Ruas *r) { memcpy(r, rn_r + 22 * i, 22); }
static const unsigned char *rn_titik(int i) { return rn_t + 32 * i; }
/* offset lajur traffic ke-lj (m, ke kanan arah jalan) di ujung k; 0 = tidak ada lajur */
static int rn_lajur(const Ruas *r, int k, int d, int lj, float *off) {
    short pi; memcpy(&pi, rn_titik(r->n[k]) + 14, 2);
    const unsigned char *p = rn_p + 64 * pi;
    int n = p[0] > 15 ? 15 : p[0], inv = (r->fl >> (k ? 9 : 10)) & 1, mid = inv ? n - p[1] : p[1], ke = 0, ada = 0;
    for (int i = d ? mid - 1 : mid; i >= 0 && i < n; i += d ? -1 : 1) {
        unsigned int b; memcpy(&b, p + 4 + 4 * (inv ? n - 1 - i : i), 4);
        if ((b & 15) != 1) continue;
        float o = (float)((int)b >> 18) * (100.0f / 8191.0f);
        if (i < mid) o = -o;
        *off = d ? -o : o; ada = 1;
        if (ke++ == lj) break;
    }
    return ada;
}
static int rn_boleh(const Ruas *r, int d, int lj) { float o; return !(r->fl & 0x82) && rn_lajur(r, d, d, lj, &o); }
/* titik lajur di ruas pada jarak u (0..1) searah jalan; koordinat port; return panjang turunan (m) */
static float rn_pos(const Ruas *r, int d, int lj, float u, float *x, float *y, float *z, float *tx, float *ty) {
    float a[3], b[3], c[3], e[3], p[3], v[3], t = d ? 1.0f - u : u;
    memcpy(a, rn_titik(r->n[0]), 12); memcpy(e, rn_titik(r->n[1]), 12);
    for (int i = 0; i < 3; i++) {
        if (r->fl & 0x100) {
            b[i] = a[i] + r->sl * (500.0f / (127.0f * 65535.0f)) * r->sh[i];
            c[i] = e[i] + r->el * (500.0f / (127.0f * 65535.0f)) * r->eh[i];
        } else { b[i] = a[i] + (e[i] - a[i]) / 3.0f; c[i] = e[i] - (e[i] - a[i]) / 3.0f; }
        float m = 1.0f - t;
        p[i] = m * m * m * a[i] + 3 * m * m * t * b[i] + 3 * m * t * t * c[i] + t * t * t * e[i];
        v[i] = 3 * m * m * (b[i] - a[i]) + 6 * m * t * (c[i] - b[i]) + 3 * t * t * (e[i] - c[i]);
    }
    float fx = d ? -v[2] : v[2], fy = d ? v[0] : -v[0], pj = sqrtf(fx * fx + fy * fy);
    if (pj < 0.01f) pj = 0.01f;
    fx /= pj; fy /= pj;
    float o0 = 0.0f, o1 = 0.0f;
    int a0 = rn_lajur(r, 0, d, lj, &o0), a1 = rn_lajur(r, 1, d, lj, &o1);
    if (!a0) o0 = o1;
    if (!a1) o1 = o0;
    float o = o0 + (o1 - o0) * t;
    *x = (p[2] - TC[0] + fy * o) * TSC; *y = (-p[0] - TC[1] - fx * o) * TSC; *z = (p[1] - TC[2]) * TSC;
    *tx = fx; *ty = fy;
    return pj;
}
/* buang ruas yang ujungnya buntu (mis. masuk parkiran), diulang sampai tidak ada lagi */
static unsigned char *hidup = 0;
static int rn_ok(int i, int d) { return !hidup || hidup[2 * i + d]; }
static void rn_saring(void) {
    int n = 2 * rn_nr, ubah = 1; short (*s)[7] = malloc(n * sizeof *s);
    hidup = (unsigned char *)calloc(n, 1);
    if (!s || !hidup) { free(s); free(hidup); hidup = 0; return; }
    for (int k = 0; k < n; k++) {
        int i = k >> 1, d = k & 1, m = 0; Ruas r; rn_ruas(i, &r);
        for (int j = 0; j < 7; j++) s[k][j] = -1;
        if (!rn_boleh(&r, d, 0)) continue;
        hidup[k] = 1;
        float x, y, z, tx, ty, ux, uy; rn_pos(&r, d, 0, 1.0f, &x, &y, &z, &tx, &ty);
        int node = r.n[d ? 0 : 1]; const unsigned char *t = rn_titik(node);
        for (int j = 0; j < t[16] && j < 7; j++) {
            unsigned short q; memcpy(&q, t + 18 + 2 * j, 2);
            if (q == i || q >= rn_nr) continue;
            Ruas v; rn_ruas(q, &v);
            int e = v.n[0] == node ? 0 : 1;
            if (!rn_boleh(&v, e, 0)) continue;
            rn_pos(&v, e, 0, 0.05f, &x, &y, &z, &ux, &uy);
            if (ux * tx + uy * ty > 0.0f) s[k][m++] = 2 * q + e;
        }
    }
    while (ubah) {
        ubah = 0;
        for (int k = 0; k < n; k++) {
            if (!hidup[k]) continue;
            int ada = 0;
            for (int j = 0; j < 7; j++) if (s[k][j] >= 0 && hidup[s[k][j]]) ada = 1;
            if (!ada) { hidup[k] = 0; ubah = 1; }
        }
    }
    free(s);
}
/* lajur searah (ax, ay) yang paling dekat; return jarak (m) */
static float rn_cari(float px, float py, float pz, float ax, float ay) {
    float best = 1e18f;
    for (int i = 0; i < rn_nr; i++) {
        Ruas r; rn_ruas(i, &r);
        float g[3]; memcpy(g, rn_titik(r.n[0]), 12);
        float qx = (g[2] - TC[0]) * TSC - px, qy = (-g[0] - TC[1]) * TSC - py;
        if (qx * qx + qy * qy > 90000.0f * TSC * TSC) continue; /* 300 m */
        for (int d = 0; d < 2; d++) {
            if (!rn_boleh(&r, d, 0) || !rn_ok(i, d)) continue;
            for (int lj = 0; lj < 3; lj++)
                for (int k = 0; k <= 16; k++) {
                    float x, y, z, tx, ty; rn_pos(&r, d, lj, k / 16.0f, &x, &y, &z, &tx, &ty);
                    if (tx * ax + ty * ay < 0.5f) continue;
                    float j = ((x - px) * (x - px) + (y - py) * (y - py) + (z - pz) * (z - pz)) / (TSC * TSC);
                    if (j < best) { best = j; js = i; jd = d; jl = lj; jt = k / 16.0f; hx = tx; hy = ty; }
                }
        }
    }
    return sqrtf(best);
}
static float pl_x = 0.0f, pl_y = 1.0f; /* arah hadap pemain */
static void ganti_jenis(float x, float y);
static void rn_muncul(float cx, float cy) {
    for (int coba = 0; coba < 40; coba++) {
        int i = rand() % rn_nr, d = rand() & 1, lj = rand() % 2; Ruas r; rn_ruas(i, &r);
        if (!rn_boleh(&r, d, lj) || !rn_ok(i, d)) continue;
        float u = (rand() % 100) / 100.0f, x, y, z, tx, ty; rn_pos(&r, d, lj, u, &x, &y, &z, &tx, &ty);
        float j = sqrtf((x - cx) * (x - cx) + (y - cy) * (y - cy)) / TSC;
        if (j < 150.0f || j > 1000.0f) continue;
        if ((x - cx) * pl_x + (y - cy) * pl_y < 0.5f * j * TSC) continue;
        ganti_jenis(x, y); js = i; jd = d; jl = lj; jt = u; hx = tx; hy = ty; ex = ey = 0.0f; henti = 0;
        tkx = x; tky = y; tkz = z; tka = atan2f(tx, ty); tkvx = tkvy = tkw = 0.0f;
        return;
    }
}
static void rn_muat(const char *dir) {
    char p[340]; unsigned short h[8]; sprintf(p, "%srn.bin", dir); FILE *f = fopen(p, "rb"); if (!f) return;
    if (fread(h, 2, 8, f) == 8) {
        rn_nt = h[1]; rn_nr = h[2];
        unsigned int n = 32 * h[1] + 64 * h[0] + 8 * h[4] + 22 * h[2];
        if (h[1] && h[2] && (rn = (unsigned char *)malloc(n)) && fread(rn, 1, n, f) == n) {
            rn_t = rn; rn_p = rn_t + 32 * h[1]; rn_r = rn_p + 64 * h[0] + 8 * h[4];
        } else { free(rn); rn = 0; }
    }
    fclose(f);
    if (rn) rn_saring();
    if (rn && rn_cari(tkx, tky, tkz, sinf(tka), cosf(tka)) > 10.0f) js = -1;
}
static float tk_laju = 1.0f; static float tk_setir, tk_kv; /* 0..1 dari sensor traffic */
static const void *v_putih = 0; static const void *v_cat[3]; /* model copsporthench */
static const void *v_polisi = 0; /* model copsport */
static int kemudi_dekat(float cx, float cy);
static void rn_jalan(float cx, float cy) {
    if (!rn) return;
    if (js < 0 || (tkx - cx) * (tkx - cx) + (tky - cy) * (tky - cy) > ((tkx - cx) * pl_x + (tky - cy) * pl_y < 0.0f ? 1000000.0f : 1000000.0f) * TSC * TSC) { rn_muncul(cx, cy); ganggu = 0; return; }
    if (ganggu || tkvx * tkvx + tkvy * tkvy > 0.04f) { henti = 60; ganggu = 0; return; } /* diam 2 detik */
    Ruas r; rn_ruas(js, &r);
    float x, y, z, tx, ty;
    if (henti > 0) {
        if (--henti) return;
        rn_cari(tkx, tky, tkz, hx, hy); rn_ruas(js, &r); /* kembali ke lajur terdekat */
        rn_pos(&r, jd, jl, jt, &x, &y, &z, &tx, &ty); ex = tkx - x; ey = tky - y;
    }
    float pj = rn_pos(&r, jd, jl, jt, &x, &y, &z, &tx, &ty);
    int kejar = 0; if ((const void *)tkp[0].v == v_cat[0]) { /* jarak pandang 151 m, waktu lolos 20 dtk: heat_01 pursuitlevels ISO */
        static int sisa, jeda_lihat, lihat;
        float jx = (cx - tkx) / TSC, jy = (cy - tky) / TSC;
        if (jeda_lihat-- <= 0) { jeda_lihat = 15; lihat = jx * jx + jy * jy < 151.0f * 151.0f && !tabrak(tkx, tky, tkz + 0.6f * TSC, cx - tkx, cy - tky, 0.0f, 0.0f); }
        if (lihat) sisa = 20 * 30; else if (sisa > 0) sisa--;
        kejar = sisa > 0; }
    if (0) { /* lepas rel: tidak dipakai */
        float ax = cx - tkx, ay = cy - tky, jm = sqrtf(ax * ax + ay * ay) / TSC, bd = atan2f(ax, ay) - tka;
        while (bd > 3.14159f) bd -= 6.28319f;
        while (bd < -3.14159f) bd += 6.28319f;
        tka += fmaxf(-0.08f, fminf(0.08f, bd));
        if (jm > 6.0f) { float v = (fabsf(bd) > 1.0f ? 11.1f : 33.3f) / 30.0f * TSC; tkx += sinf(tka) * v; tky += cosf(tka) * v; tanah(tkx, tky, &tkz); sudah_tanah = 1; }
        henti = -1; return;
    }
    if (kejar && kemudi_dekat(cx, cy)) { henti = -1; return; }
    if (henti < 0) { /* kejaran selesai: kembali ke lajur */
        henti = 0; rn_cari(tkx, tky, tkz, sinf(tka), cosf(tka)); if (js < 0) return;
        rn_ruas(js, &r); rn_pos(&r, jd, jl, jt, &x, &y, &z, &tx, &ty); ex = tkx - x; ey = tky - y; return;
    }
    float laju = 11.1f;
    if (kejar) {
        static float px, py, vp;
        float dx = (cx - px) / TSC, dy = (cy - py) / TSC, sp = sqrtf(dx * dx + dy * dy) * 30.0f;
        px = cx; py = cy; if (sp < 150.0f) vp += (sp - vp) * 0.2f;
        float kx = (cx - tkx) / TSC, ky = (cy - tky) / TSC, jr = sqrtf(kx * kx + ky * ky);
        laju = jr > 15.0f ? fmaxf(vp + 8.0f, 22.0f) : jr > 6.0f ? vp : vp * 0.8f;
        laju = fminf(laju, 85.6f);
        if (fabsf(tk_setir) > 0.15f) laju = fminf(laju, 16.0f);
        tk_kv += fmaxf(-0.6f, fminf(0.30f, laju - tk_kv)); laju = tk_kv;
    } else { tk_kv = 11.1f; tk_setir = 0.0f; }
    jt += laju * tk_laju / 30.0f / pj; /* 40 km/jam */
    if (jt >= 1.0f) { /* ujung ruas: pilih yang paling lurus */
        rn_pos(&r, jd, jl, 1.0f, &x, &y, &z, &tx, &ty);
        int node = r.n[jd ? 0 : 1], pilih = -1, pd = 0; float lurusnya = 0.0f;
        const unsigned char *t = rn_titik(node);
        for (int k = 0; k < t[16] && k < 7; k++) {
            unsigned short i; memcpy(&i, t + 18 + 2 * k, 2);
            if (i == js || i >= rn_nr) continue;
            Ruas q; rn_ruas(i, &q);
            int d = q.n[0] == node ? 0 : 1;
            if (!rn_boleh(&q, d, 0) || !rn_ok(i, d)) continue;
            float qx, qy, qz, ux, uy; rn_pos(&q, d, jl, 0.05f, &qx, &qy, &qz, &ux, &uy);
            float c = ux * tx + uy * ty; if (kejar && c > -0.3f) { float ax = cx - qx, ay = cy - qy; c = 2.0f + (ux * ax + uy * ay) / (sqrtf(ax * ax + ay * ay) + 0.01f); }
            if (c > lurusnya) { lurusnya = c; pilih = i; pd = d; }
        }
        if (pilih < 0) { js = -1; return; } /* jalan buntu: pindah */
        js = pilih; jd = pd; jt = 0.0f; rn_ruas(js, &r);
        if (kejar) { rn_pos(&r, jd, jl, 0.0f, &x, &y, &z, &tx, &ty); ex = tkx - x; ey = tky - y; }
    }
    rn_pos(&r, jd, jl, jt, &x, &y, &z, &tx, &ty); hx = tx; hy = ty;
    float e = sqrtf(ex * ex + ey * ey), turun = 3.0f / 30.0f * TSC;
    if (e > turun) { ex *= (e - turun) / e; ey *= (e - turun) / e; } else ex = ey = 0.0f;
    float gx = tkx, gy = tky;
    tkx = x + ex; tky = y + ey; tkz = z; { unsigned int h0 = sceKernelGetSystemTimeLow(); tanah(tkx, tky, &tkz); a_tnh += sceKernelGetSystemTimeLow() - h0; } sudah_tanah = 1;
    gx = tkx - gx; gy = tky - gy;
    float gp = sqrtf(gx * gx + gy * gy), arah = atan2f(tx, ty);
    if (gp > 0.05f * TSC && gp < 2.0f * TSC && gx * tx + gy * ty > 0.7f * gp) arah = atan2f(gx, gy);
    float beda = arah - tka;
    while (beda > 3.14159f) beda -= 6.28319f;
    while (beda < -3.14159f) beda += 6.28319f;
    if (kejar) {
        tk_setir += (fmaxf(-0.55f, fminf(0.55f, beda * 1.5f)) - tk_setir) * 0.2f;
        tka += fmaxf(-0.12f, fminf(0.12f, beda * 0.2f));
    } else tka += fmaxf(-0.08f, fminf(0.08f, beda));
}
/* traffic banyak: tiap mobil disimpan di sini, ditukar ke variabel tk* saat diproses */
#define NMOBIL 24
static int tk_jeda, tk_menempel, tk_lepas, tk_tempel;
static float tk_tps, tk_tpd, tk_tpa, tk_tpl, tk_tplama, tk_ra, tk_lx, tk_ly, tk_jari = 0.30f, tk_massa = 1680.0f;
static float tk_panjang = 2.25f, tk_lebar = 0.9f, tk_tengah_x = 0.0f, tk_tengah_y = 0.0f;
typedef struct {
    Part p[12]; Tex t[16]; unsigned int np, nt;
    float x, y, z, a, vx, vy, w, r;
    int js, jd, jl, henti, ganggu; float jt, ex, ey, hx, hy;
    int jeda, menempel, lepas, tempel; float tps, tpd, tpa, tpl, tplama, ra, lx, ly, jari, massa, pelan;
    float panjang, lebar;
 float setir, kv; } Mobil;
static Mobil mobil[NMOBIL]; static int n_mobil = 0;
#define TUKAR(A) A(x, tkx) A(y, tky) A(z, tkz) A(a, tka) A(vx, tkvx) A(vy, tkvy) A(w, tkw) A(r, tkr) \
    A(js, js) A(jd, jd) A(jl, jl) A(henti, henti) A(ganggu, ganggu) A(jt, jt) A(ex, ex) A(ey, ey) A(hx, hx) A(hy, hy) \
    A(jeda, tk_jeda) A(menempel, tk_menempel) A(lepas, tk_lepas) A(tempel, tk_tempel) A(tps, tk_tps) A(tpd, tk_tpd) \
    A(tpa, tk_tpa) A(tpl, tk_tpl) A(tplama, tk_tplama) A(ra, tk_ra) A(lx, tk_lx) A(ly, tk_ly) A(jari, tk_jari) A(massa, tk_massa) A(pelan, tk_laju) A(panjang, tk_panjang) A(lebar, tk_lebar) A(setir, tk_setir) A(kv, tk_kv) A(np, tknp) A(nt, tknt)
static const float *kotak_roda(const Vtx *vt, const unsigned short *ix, unsigned int nh) {
    static struct { const Vtx *vt; const unsigned short *ix; unsigned int nh; float k[4]; } c[96];
    static int nc = 0; static float sem[4];
    for (int i = 0; i < nc; i++) if (c[i].ix == ix && c[i].vt == vt && c[i].nh == nh) return c[i].k;
    float *o = sem;
    if (nc < 96) { c[nc].vt = vt; c[nc].ix = ix; c[nc].nh = nh; o = c[nc++].k; }
    o[0] = o[2] = 1e9f; o[1] = o[3] = -1e9f;
    for (unsigned int q = 0; q < nh; q++) { const Vtx *v = &vt[ix[q]]; o[0] = fminf(o[0], v->x); o[1] = fmaxf(o[1], v->x); o[2] = fminf(o[2], v->z); o[3] = fmaxf(o[3], v->z); }
    return o;
}
static float miring_traffic(float ta) { /* kemiringan dari tinggi jalur */
    if (!rn || js < 0) return 0.0f;
    Ruas r; rn_ruas(js, &r);
    float x0, y0, z0, x1, y1, z1, fx, fy;
    rn_pos(&r, jd, jl, fmaxf(0.0f, jt - 0.02f), &x0, &y0, &z0, &fx, &fy);
    rn_pos(&r, jd, jl, fminf(1.0f, jt + 0.02f), &x1, &y1, &z1, &fx, &fy);
    float dx = x1 - x0, dy = y1 - y0, h = sqrtf(dx * dx + dy * dy);
    if (h < 0.001f) return 0.0f;
    return atanf((z1 - z0) / h * (sinf(ta) * fx + cosf(ta) * fy));
}
static int tr_no = 0;
static void mobil_ambil(int n) { tr_no = n;
    Mobil *m = &mobil[n];
#define A(f, g) g = m->f;
    TUKAR(A)
#undef A
    memcpy(tkp, m->p, sizeof tkp); memcpy(tkt, m->t, sizeof tkt);
}
static void mobil_simpan(int n) {
    Mobil *m = &mobil[n];
#define A(f, g) m->f = g;
    TUKAR(A)
#undef A
    memcpy(m->p, tkp, sizeof tkp); memcpy(m->t, tkt, sizeof tkt);
}
/* kemudi kejar dekat: kemudi pintar (sebagian dari dekompilasi, sisanya buatan sendiri) */
static int ada_mobil(float fx, float fy, float jauh) { /* mobil lain di lorong depan */
    for (int m = 0; m < n_mobil; m++) {
        if (m == tr_no || fabsf(mobil[m].z - tkz) > 3.0f * TSC) continue;
        float dx = (mobil[m].x - tkx) / TSC, dy = (mobil[m].y - tky) / TSC, a = dx * fx + dy * fy;
        if (a > 1.0f && a < jauh && fabsf(dx * fy - dy * fx) < 2.4f) return 1;
    }
    return 0;
}
static int kemudi_dekat(float cx, float cy) {
    static float px, py, vp, putar, mau_h, sisi = 1.0f, mx0, my0, rx, ry, rtx, rty;
    static int hit, bebas, jalan, ada, hilang, aktif, mundur, macet, cek;
    float dx = (cx - px) / TSC, dy = (cy - py) / TSC, sp = sqrtf(dx * dx + dy * dy) * 30.0f;
    px = cx; py = cy; if (sp < 150.0f) vp += (sp - vp) * 0.2f;
    float kx = (cx - tkx) / TSC, ky = (cy - tky) / TSC, jr = sqrtf(kx * kx + ky * ky), zt = tkz + 0.6f * TSC;
    float beda0 = atan2f(kx, ky) - tka;
    while (beda0 > 3.14159f) beda0 -= 6.28319f;
    while (beda0 < -3.14159f) beda0 += 6.28319f;
    if (mundur > 0 && jr < 155.0f) { /* mundur sambil memutar hidung ke arah pemain */
        mundur--;
        float fx = sinf(tka), fy = cosf(tka), langkah = 5.0f / 30.0f * TSC, uji = langkah + 2.4f * TSC;
        if (!tabrak(tkx, tky, zt, -fx * uji, -fy * uji, fy * 0.9f * TSC, -fx * 0.9f * TSC) && !ada_mobil(-fx, -fy, 5.0f)) {
            tkx -= fx * langkah; tky -= fy * langkah; tanah(tkx, tky, &tkz);
            tka += beda0 > 0.0f ? 0.035f : -0.035f;
            tk_setir += ((beda0 > 0.0f ? -0.45f : 0.45f) - tk_setir) * 0.2f;
        } else mundur = 0;
        tk_kv = 0.0f; putar = 0.0f; sudah_tanah = 1; ex = ey = 0.0f; return 1;
    }
    if (jr > (aktif ? 155.0f : 151.0f)) { hit = 0; aktif = 0; return 0; } /* lepas rel penuh */
    if (!aktif) { aktif = 1; mau_h = tka; putar = 0.0f; macet = 0; cek = 0; mx0 = tkx; my0 = tky; }
    float ax = cx - tkx + pl_x * fmaxf(vp, 4.0f) * TSC, ay = cy - tky + pl_y * fmaxf(vp, 4.0f) * TSC;
    float al = sqrtf(ax * ax + ay * ay) + 0.001f; ax /= al; ay /= al;
    if (0) { /* fokus ke pemain: tanpa tarikan jalan */
        jalan = 30; ada = rn_cari(tkx, tky, tkz, sinf(tka), cosf(tka)) < 40.0f;
        if (ada) { Ruas r; rn_ruas(js, &r); float z; rn_pos(&r, jd, jl, jt, &rx, &ry, &z, &rtx, &rty); }
    }
    if (ada) {
        float s = ((tkx - rx) * rty - (tky - ry) * rtx) / TSC, o = fabsf(s) - 8.0f;
        if (o > 0.0f && fabsf((cx - rx) * rty - (cy - ry) * rtx) < 8.0f * TSC) { float k = fminf(1.0f, o / 8.0f) * (s > 0.0f ? -1.0f : 1.0f); ax += rty * k; ay -= rtx * k; }
    }
    float mau = atan2f(ax, ay);
    /* pilih arah yang bebas tembok DAN mobil; sisi terakhir dicoba lebih dulu */
    static const float sudut[11] = { 0.0f, 0.35f, -0.35f, 0.7f, -0.7f, 1.2f, -1.2f, 1.75f, -1.75f, 2.3f, -2.3f };
    float jauh = fminf(45.0f, tk_kv * 1.1f + 7.0f); int dapat = 0;
    for (int lewat = 0; lewat < 2 && !dapat; lewat++)
        for (int k = 0; k < 11; k++) {
            float u = mau + sudut[k] * sisi, fx = sinf(u), fy = cosf(u);
            if (!lewat && ada_mobil(fx, fy, fminf(jauh, jr - 3.0f))) continue;
            if (tabrak(tkx, tky, zt, fx * jauh * TSC, fy * jauh * TSC, fy * 0.9f * TSC, -fx * 0.9f * TSC)) continue;
            if (k) sisi = sudut[k] * sisi > 0.0f ? 1.0f : -1.0f;
            mau = u; dapat = 1; break;
        }
    float h = mau - mau_h; /* arah tujuan dihaluskan */
    while (h > 3.14159f) h -= 6.28319f;
    while (h < -3.14159f) h += 6.28319f;
    mau_h += h * 0.6f;
    float laju = jr > 15.0f ? fmaxf(vp + 8.0f, 22.0f) : jr > 6.0f ? fmaxf(vp, 8.0f) : vp * 0.8f;
    laju = fminf(laju, 85.6f);
    float beda = mau_h - tka;
    while (beda > 3.14159f) beda -= 6.28319f;
    while (beda < -3.14159f) beda += 6.28319f;
    float lengkung = (1.0f - cosf(beda)) * tk_kv / fmaxf(laju, 1.0f);
    laju = fminf(laju, fmaxf(11.1f, 125.0f - lengkung * 263.9f));
    if (!dapat) laju = fminf(laju, 6.0f);
    { float dekat = 35.0f, samping = 0.0f; /* hindar traffic: belok, tanpa rem */
      for (int m = 0; m < n_mobil; m++) {
          if (m == tr_no || fabsf(mobil[m].z - tkz) > 3.0f * TSC) continue;
          float dx = (mobil[m].x - tkx) / TSC, dy = (mobil[m].y - tky) / TSC;
          float d = dx * sinf(tka) + dy * cosf(tka), l = dx * cosf(tka) - dy * sinf(tka);
          if (d > 0.0f && d < dekat && fabsf(l) < 2.6f) { dekat = d; samping = l; }
      }
      if (dekat < 35.0f) {
          float arah = samping >= 0.0f ? -1.0f : 1.0f, belok = atan2f(3.2f, fmaxf(dekat, 6.0f));
          float u = tka + arah * belok;
          if (tabrak(tkx, tky, zt, sinf(u) * dekat * TSC, cosf(u) * dekat * TSC, 0.0f, 0.0f)) arah = -arah;
          if (beda * arah < belok) beda = arah * belok;
      } }
    { static float rem = 1e9f; static int rem_t;
      if (rem_t-- <= 0) { rem_t = 3; float d = jarak(tkx, tky, zt, sinf(tka), cosf(tka), fminf(80.0f, tk_kv * tk_kv / 24.0f + 8.0f) * TSC); rem = d < 0.0f ? 1e9f : d / TSC; }
      if (rem < 1e8f) laju = fminf(laju, fmaxf(6.0f, sqrtf(24.0f * fmaxf(0.0f, rem - 4.0f)))); }
    tk_kv += fmaxf(-0.6f, fminf(0.30f, laju - tk_kv));
    float mp = fmaxf(-0.07f, fminf(0.07f, beda * 0.12f)); /* setir berinersia: tidak patah */
    putar += fmaxf(-0.02f, fminf(0.02f, mp - putar));
    tk_setir += (fmaxf(-0.55f, fminf(0.55f, putar * 9.0f)) - tk_setir) * 0.2f;
    if (tk_kv > 0.5f) tka += putar;
    float fx = sinf(tka), fy = cosf(tka), maju = tk_kv / 30.0f * TSC, uji = maju + 2.2f * TSC;
    if (maju > 0.0f && !tabrak(tkx, tky, zt, fx * uji, fy * uji, fy * 0.9f * TSC, -fx * 0.9f * TSC)) {
        tkx += fx * maju; tky += fy * maju; tanah(tkx, tky, &tkz); macet = 0;
    } else { tk_kv = 0.0f; if (laju > 1.0f) macet++; }
    if (++cek >= 90) { /* 3 detik tidak bergerak 3 m */
        if (jr > 12.0f && (tkx - mx0) * (tkx - mx0) + (tky - my0) * (tky - my0) < 9.0f * TSC * TSC) mundur = 60;
        cek = 0; mx0 = tkx; my0 = tky;
    }
    if (macet > 6) { mundur = 36; macet = 0; } /* nabrak dinding: mundur dulu */
    sudah_tanah = 1; ex = ey = 0.0f;
    return 1;
}
static float tr_kp, tr_panjang, tr_tengah_x; static unsigned int trnp;
static void gandeng_baca(float x, float y, float a, float *ox, float *oy, float *oa);
/* sensor (buatan sendiri): traffic di depan sejajar lajur; <7 m berhenti, 7-15 m melambat */
static int lihat_traffic(float x, float y, float a, float bx, float by, float *maju) {
    float dx = (bx - x) / TSC, dy = (by - y) / TSC, s = dx * cosf(a) - dy * sinf(a);
    *maju = dx * sinf(a) + dy * cosf(a);
    return *maju > 0.0f && *maju < 15.0f && fabsf(s) < 2.5f;
}
static float sensor_traffic(int n, float px, float py, float pz) {
    float v = 1.0f;
    for (int m = 0; m < n_mobil; m++) {
        float maju, balik;
        if (m == n || fabsf(mobil[m].z - tkz) > 3.0f * TSC || !lihat_traffic(tkx, tky, tka, mobil[m].x, mobil[m].y, &maju)) continue;
        if (n < m && lihat_traffic(mobil[m].x, mobil[m].y, mobil[m].a, tkx, tky, &balik)) continue; /* saling lihat: satu jalan dulu */
        v = fminf(v, fmaxf(0.0f, (maju - 7.0f) / 8.0f));
    }
    for (int m = 0; m < n_mobil; m++) { /* titik sepanjang trailer SEMI */
        if (m == n || !trnp || mobil[m].massa <= 9000.0f || fabsf(mobil[m].z - tkz) > 3.0f * TSC) continue;
        float ox, oy, oa, maju;
        { int lama = tr_no; tr_no = m; gandeng_baca(mobil[m].x, mobil[m].y, mobil[m].a, &ox, &oy, &oa); tr_no = lama; }
        for (int i = 0; i <= 4; i++) { /* 5 titik di badan trailer */
            float e = tr_tengah_x + tr_panjang * (i * 0.5f - 1.0f) * TSC;
            if (lihat_traffic(tkx, tky, tka, ox + sinf(oa) * e, oy + cosf(oa) * e, &maju))
                v = fminf(v, fmaxf(0.0f, (maju + 2.25f - tk_panjang - 7.0f) / 8.0f));
        }
    }
    /* mobil pemain: berhenti di jarak pusat 5,5 m (celah 1 m, dua mobil 4,5 m). Lawan AI belum ada */
    float maju;
    if (fabsf(pz - tkz) <= 3.0f * TSC && lihat_traffic(tkx, tky, tka, px, py, &maju))
        v = fminf(v, fmaxf(0.0f, (maju - 5.5f) / 8.0f));
    return v;
}
static void muat_model(const char *dir, const char *model, const char *tekstur) {
    char p[340], m[4]; unsigned int hd[2], cnt[24], n = 0; int id[12]; float zm = 1e9f;
    tknp = tknt = 0; sprintf(p, "%s%s", dir, model); FILE *f = fopen(p, "rb"); if (!f) return;
    if (fread(m, 1, 4, f) != 4 || memcmp(m, "MWCR", 4) || fread(hd, 4, 2, f) != 2 || hd[1] > 12 || fread(cnt, 4, hd[1] * 2, f) != hd[1] * 2) { fclose(f); return; }
    for (unsigned int k = 0; k < hd[1]; k++) {
        Part *q = &tkp[k]; q->nv = cnt[2 * k]; q->ni = cnt[2 * k + 1];
        q->v = (Vtx *)memalign(16, q->nv * sizeof(Vtx)); q->i = (unsigned short *)memalign(16, q->ni * 2);
        if (!q->v || !q->i || fread(q->v, sizeof(Vtx), q->nv, f) != q->nv || fread(q->i, 2, q->ni, f) != q->ni) { fclose(f); return; }
    }
    if (fread(id, 4, hd[1], f) != hd[1]) { fclose(f); return; }
    fclose(f);
    for (unsigned int k = 0; k < hd[1]; k++) { tkp[k].tex = id[k]; for (unsigned int q = 0; q < tkp[k].nv; q++) if (tkp[k].v[q].z < zm) zm = tkp[k].v[q].z; }
    for (unsigned int k = 0; k < hd[1]; k++) for (unsigned int q = 0; q < tkp[k].nv; q++) { Vtx *v = &tkp[k].v[q]; v->x *= TSC; v->y *= TSC; v->z = (v->z - zm) * TSC; } lm_zm = zm;
    sprintf(p, "%s%s", dir, tekstur); f = fopen(p, "rb");
    if (f) {
        if (fread(m, 1, 4, f) == 4 && !memcmp(m, "MWTX", 4) && fread(&n, 4, 1, f) == 1 && n <= 16)
            for (unsigned int k = 0; k < n; k++) {
                unsigned int wh[2]; if (fread(wh, 4, 2, f) != 2) break;
                unsigned int *px = (unsigned int *)memalign(16, wh[0] * wh[1] * 4);
                if (!px || fread(px, 4, wh[0] * wh[1], f) != wh[0] * wh[1]) break;
                tkt[k].w = wh[0]; tkt[k].h = wh[1]; tkt[k].px = px; tknt = k + 1;
            }
        fclose(f);
    }
    tknp = hd[1];
    for (unsigned int k = 0; k < tknp; k++) /* jari-jari ban dari ukuran separuh depan */
        if (tkp[k].tex >= 0 && tkp[k].tex == (int)tknt - 1) {
            float z0 = 1e9f, z1 = -1e9f;
            for (unsigned int q = 0; q < tkp[k].ni / 2; q++) { float z = tkp[k].v[tkp[k].i[q]].z; z0 = fminf(z0, z); z1 = fmaxf(z1, z); }
            if (z1 > z0) tk_jari = (z1 - z0) * 0.5f / TSC;
        }
    { float x0=1e9f,x1=-1e9f,y0=1e9f,y1=-1e9f;
      for (unsigned int k=0;k<tknp;k++) for (unsigned int q=0;q<tkp[k].nv;q++) {
        float xx=tkp[k].v[q].x, yy=tkp[k].v[q].y;
        x0=fminf(x0,xx); x1=fmaxf(x1,xx); y0=fminf(y0,yy); y1=fmaxf(y1,yy); }
      if (x1>x0) tk_panjang=(x1-x0)*0.5f/TSC;
      if (y1>y0) tk_lebar=(y1-y0)*0.5f/TSC;
      tk_tengah_x = (x0 + x1) * 0.5f; tk_tengah_y = (y0 + y1) * 0.5f; }
}
static Part trp[12]; static Tex trt[16]; static unsigned int trnp = 0, trnt = 0;
static float tr_jari = 0.30f, tr_kp, tr_poros, tr_ra, tr_lx, tr_ly;
static float tr_panjang = 2.25f, tr_lebar = 0.9f, tr_tengah_x = 0.0f, tr_tengah_y = 0.0f, tr_z_dek = 0.0f; static float trx[NMOBIL], try_[NMOBIL]; static int trada[NMOBIL];
#define tr_x trx[tr_no]
#define tr_y try_[tr_no]
#define tr_ada trada[tr_no]
/* trailer mengikuti titik gandeng (buatan sendiri): gandar trailer tertarik di belakangnya */
static void gandeng(float x, float y, float a, float *ox, float *oy, float *oa) {
    float kx = x - sinf(a) * 2.75f * TSC, ky = y - cosf(a) * 2.75f * TSC, L = tr_kp - tr_poros;
    float dx = kx - tr_x, dy = ky - tr_y, d = sqrtf(dx * dx + dy * dy), b = a;
    if (tr_ada && d > 0.5f * L && d < 2.0f * L) b = a + fmaxf(-1.2f, fminf(1.2f, remainderf(atan2f(dx, dy) - a, 6.2831853f)));
    tr_x = kx - sinf(b) * L; tr_y = ky - cosf(b) * L; tr_ada = 1;
    *ox = kx - sinf(b) * tr_kp; *oy = ky - cosf(b) * tr_kp; *oa = b;
}
/* read-only: posisi trailer tanpa ubah state (untuk tabrakan) */
static void gandeng_baca(float x, float y, float a, float *ox, float *oy, float *oa) {
    float kx = x - sinf(a) * 2.75f * TSC, ky = y - cosf(a) * 2.75f * TSC, L = tr_kp - tr_poros;
    float dx = kx - tr_x, dy = ky - tr_y, d = sqrtf(dx * dx + dy * dy), b = a;
    if (tr_ada && d > 0.5f * L && d < 2.0f * L) b = a + fmaxf(-1.2f, fminf(1.2f, remainderf(atan2f(dx, dy) - a, 6.2831853f)));
    *ox = kx - sinf(b) * tr_kp; *oy = ky - cosf(b) * tr_kp; *oa = b;
}
/* zona dan bobot jenis traffic dari data ISO */
static const struct { const char *f; int w; } ZP[8][8] = {
  { {"ha.bin",40}, {"pickupa.bin",40}, {"news.bin",0}, {"taksi.bin",20} , {"copsport.bin",100}},
  { {"semi.bin",10}, {"semi.bin",10}, {"minivan.bin",20}, {"sed_a.bin",20}, {"pickupa.bin",10}, {"coup.bin",20} , {"copsport.bin",100}},
  { {"stwag.bin",30}, {"pickupa.bin",30}, {"cemtr.bin",10}, {"coup.bin",20}, {"taksi.bin",10} , {"copsport.bin",100}},
  { {"taksi.bin",40}, {"ha.bin",40}, {"vanb.bin",0}, {"stwag.bin",20}, {"minivan.bin",0} , {"copsport.bin",100}},
  { {"semi.bin",10}, {"semi.bin",10}, {"court.bin",20}, {"sed_c.bin",20}, {"dmptr.bin",10}, {"news.bin",20} , {"copsport.bin",100}},
  { {"minivan.bin",30}, {"pizza.bin",30}, {"coup.bin",30}, {"news.bin",10}, {"stwag.bin",30} , {"copsport.bin",100}},
  { {"taksi.bin",25}, {"garb.bin",10}, {"news.bin",10}, {"fire.bin",10}, {"sed_a.bin",25}, {"court.bin",20} , {"copsport.bin",100}},
  { {"taksi.bin",25}, {"coup.bin",20}, {"garb.bin",10}, {"pizza.bin",20}, {"pickupa.bin",10}, {"sed_a.bin",25} , {"copsport.bin",100}} };
static const struct { int pola, n; float p[18][2]; } ZT[11] = {
  { 5, 14, { {-173.0f,2971.2f}, {148.2f,3005.5f}, {529.3f,2984.1f}, {910.4f,3014.0f}, {1330.0f,3061.2f}, {1625.5f,2902.7f}, {1779.6f,2603.0f}, {1938.0f,2380.3f}, {1968.0f,2264.7f}, {1890.9f,2042.0f}, {1642.6f,1875.0f}, {1021.7f,2042.0f}, {289.5f,2406.0f}, {-151.6f,2808.5f} } },
  { 6, 10, { {2213.9f,735.3f}, {2054.7f,784.8f}, {1163.4f,607.9f}, {650.6f,317.9f}, {420.7f,-255.1f}, {869.9f,-545.1f}, {1280.1f,-654.7f}, {1793.0f,-516.8f}, {2447.3f,-194.9f}, {2249.2f,607.9f} } },
  { 3, 12, { {6.7f,3896.4f}, {33.4f,3317.7f}, {60.1f,2970.4f}, {1052.9f,2970.4f}, {1787.4f,3152.9f}, {2513.0f,3651.5f}, {2797.9f,4466.2f}, {2477.4f,4720.0f}, {1996.6f,4475.1f}, {1742.9f,4172.4f}, {821.4f,4248.1f}, {167.0f,4163.5f} } },
  { 1, 7, { {-658.2f,2421.2f}, {-243.7f,1989.0f}, {1088.6f,1497.6f}, {1479.4f,1556.8f}, {1432.0f,1852.8f}, {413.5f,2143.0f}, {-332.5f,2569.3f} } },
  { 1, 8, { {-297.0f,4505.5f}, {-522.0f,4031.8f}, {-776.6f,2598.9f}, {-610.8f,2125.2f}, {-18.7f,2480.5f}, {129.3f,3392.3f}, {64.2f,4256.8f}, {28.7f,4582.5f} } },
  { 1, 7, { {2184.0f,4819.3f}, {-184.5f,4766.0f}, {-154.9f,4292.3f}, {318.8f,4138.4f}, {964.2f,4203.5f}, {1941.2f,4221.3f}, {2201.7f,4706.8f} } },
  { 1, 12, { {2829.4f,3889.7f}, {2669.5f,3315.3f}, {2551.1f,2640.3f}, {2291.3f,1866.8f}, {1633.3f,1509.4f}, {1165.5f,1550.8f}, {1207.0f,1941.6f}, {1782.8f,1805.6f}, {2028.1f,1865.5f}, {2018.2f,2622.6f}, {1917.5f,3350.9f}, {2521.5f,3931.1f} } },
  { 4, 5, { {736.5f,1087.4f}, {-286.5f,-305.5f}, {223.5f,-779.8f}, {635.1f,73.2f}, {942.3f,1006.8f} } },
  { 4, 18, { {42.6f,-718.3f}, {1123.8f,-1289.9f}, {2764.2f,-463.5f}, {2745.6f,316.3f}, {2453.5f,984.3f}, {1161.0f,1096.2f}, {862.8f,1021.6f}, {723.0f,698.5f}, {679.5f,443.7f}, {657.7f,244.9f}, {1459.3f,620.8f}, {2145.9f,707.8f}, {2239.2f,465.5f}, {2354.1f,-137.3f}, {1916.0f,-392.0f}, {1537.0f,-538.1f}, {813.1f,-463.5f}, {334.6f,-264.7f} } },
  { 7, 10, { {5185.9f,274.5f}, {4897.0f,1800.5f}, {4681.2f,2176.2f}, {2746.8f,1592.7f}, {1206.9f,1428.3f}, {1218.4f,969.6f}, {2405.7f,954.2f}, {2644.7f,121.5f}, {2957.0f,-429.7f}, {4055.6f,-499.1f} } },
  { 2, 10, { {4175.1f,4016.0f}, {4498.6f,2604.3f}, {4586.8f,1957.2f}, {3910.4f,1643.5f}, {2616.3f,1378.8f}, {1028.2f,1271.0f}, {1008.5f,1820.0f}, {2116.3f,2084.7f}, {2518.3f,3202.3f}, {3547.6f,3957.1f} } } };
static Mobil zt_cetak[NMOBIL]; static const char *zt_nama[NMOBIL]; static int n_jenis;
static void ganti_jenis(float x, float y) {
    float zx = x / TSC + TC[0], zy = y / TSC + TC[1];
    int pola = 0;
    for (int z = 0; z < 11; z++) {
        int di = 0;
        for (int i = 0, j = ZT[z].n - 1; i < ZT[z].n; j = i++) {
            const float *a = ZT[z].p[i], *b = ZT[z].p[j];
            if ((a[1] > zy) != (b[1] > zy) && zx < a[0] + (zy - a[1]) * (b[0] - a[0]) / (b[1] - a[1])) di = !di;
        }
        if (di) { pola = ZT[z].pola; break; }
    }
    int w[8], c[8], total = 0;
    for (int e = 0; e < 8; e++) {
        w[e] = 0; c[e] = -1;
        for (int k = 0; ZP[pola][e].f && k < n_jenis; k++)
            if (!strcmp(zt_nama[k], ZP[pola][e].f)) { c[e] = k; w[e] = ZP[pola][e].w; break; }
        total += w[e];
    }
    if (total <= 0) return;
    int r = rand() % total, e = 0;
    while (r >= w[e]) r -= w[e++];
    const Mobil *m = &zt_cetak[c[e]];
    memcpy(tkp, m->p, sizeof tkp); memcpy(tkt, m->t, sizeof tkt); tknp = m->np; tknt = m->nt;
    tk_massa = m->massa; tk_jari = m->jari; tk_panjang = m->panjang; tk_lebar = m->lebar;
}
static void muat_trailer(const char *dir) {
    tk_jari = 0.30f; muat_model(dir, "trailerlog.bin", "trailerlogtex.bin");
    if (!tknp) return;
    memcpy(trp, tkp, sizeof tkp); memcpy(trt, tkt, sizeof tkt); trnp = tknp; trnt = tknt; tr_jari = tk_jari;
    tr_panjang = tk_panjang; tr_lebar = tk_lebar; tr_tengah_x = tk_tengah_x; tr_tengah_y = tk_tengah_y;
    tr_z_dek = 1e9f;
    for (unsigned int k = 0; k < tknp; k++) {
        if (tkp[k].tex == (int)tknt - 1) continue;
        for (unsigned int q = 0; q < tkp[k].nv; q++) if (tkp[k].v[q].z < tr_z_dek) tr_z_dek = tkp[k].v[q].z;
    }
    if (tr_z_dek > 1e8f) tr_z_dek = 0.0f;
    float hi = -1e9f, jum = 0.0f; unsigned int n = 0;
    for (unsigned int k = 0; k < tknp; k++) for (unsigned int q = 0; q < tkp[k].nv; q++) {
        hi = fmaxf(hi, tkp[k].v[q].x);
        if (tkp[k].tex == (int)tknt - 1) { jum += tkp[k].v[q].x; n++; }
    }
    tr_kp = hi - 1.0f * TSC; tr_poros = n ? jum / n : -5.9f * TSC;
}
static void lampu_traffic(void) {
    int j = 0;
    while (j < lm_n && lm_kunci[j] != (const void *)tkp[0].v) j++;
    if (j == lm_n || lm_pos[j][0] == 0.0f) return;
    sceGuDisable(GU_TEXTURE_2D); sceGuDisable(GU_LIGHTING); sceGuDisable(GU_ALPHA_TEST); sceGuDisable(GU_CULL_FACE);
    sceGuEnable(GU_BLEND); sceGuDepthMask(GU_TRUE);
    sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_FIX, 0, 0xffffff);
    for (int k = -1; k <= 1; k += 2)
        cahaya_mobil(lm_pos[j][0] + 0.12f, k * lm_pos[j][1], lm_pos[j][2], 0.18f, 0x80fff4e8);
    sceGuDepthMask(GU_FALSE);
    sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0);
}
static void muat_taksi(const char *dir) {
    float lm_isi[24][3] = { { 0 } };
    { char q[300]; snprintf(q, sizeof q, "%slampu_traffic.bin", dir); FILE *f = fopen(q, "rb");
      if (f) { if (fread(lm_isi, 12, 24, f) != 24) memset(lm_isi, 0, sizeof lm_isi); fclose(f); } }
    lm_n = 0;
    muat_trailer(dir);
    static const char *daftar[NMOBIL][2] = { { "taksi.bin", "takstex.bin" }, { "ha.bin", "hatex.bin" }, { "pickupa.bin", "pickupatex.bin" }, { "news.bin", "newstex.bin" }, { "coup.bin", "couptex.bin" }, { "stwag.bin", "stwagtex.bin" }, { "sed_a.bin", "sed_atex.bin" }, { "sed_c.bin", "sed_ctex.bin" }, { "court.bin", "courttex.bin" }, { "suva.bin", "suvatex.bin" }, { "vanb.bin", "vanbtex.bin" }, { "pizza.bin", "pizzatex.bin" }, { "copsport.bin", "copsporttex.bin" }, { "minivan.bin", "minivantex.bin" }, { "amb.bin", "ambtex.bin" }, { "cemtr.bin", "cemtrtex.bin" }, { "dmptr.bin", "dmptrtex.bin" }, { "fire.bin", "firetex.bin" }, { "garb.bin", "garbtex.bin" }, { "semi.bin", "semitex.bin" }, { "copmidsize.bin", "copmidsizetex.bin" }, { "copsuv.bin", "copsuvtex.bin" }, { "copgto.bin", "copgtotex.bin" }, { "copsporthench.bin", "copsporthenchtex.bin" } };
    static const float berat[NMOBIL] = { 1680.0f, 1680.0f, 3000.0f, 3000.0f, 1680.0f, 1680.0f, 1680.0f, 1680.0f, 1680.0f, 3000.0f, 3000.0f, 1680.0f, 1680.0f, 3000.0f, 5000.0f, 5000.0f, 5000.0f, 5000.0f, 5000.0f, 10000.0f, 1680.0f, 1680.0f, 1680.0f, 1680.0f };
    const float a0 = -82.66f;
    for (int n = 0; n < NMOBIL; n++) {
        tk_jari = 0.30f; tk_massa = berat[n]; muat_model(dir, daftar[n][0], daftar[n][1]);
        if (!tknp) continue;
        float maju = (8.0f + 10.0f * n_mobil) * TSC; /* berderet di depan titik SELECT */
        tkx = -155.565f + sinf(a0) * maju; tky = 15.576f + cosf(a0) * maju; tkz = 3.452f; tka = a0;
        tk_laju = 1.0f; js = -1; jd = jl = henti = ganggu = 0; jt = ex = ey = hx = 0.0f; hy = 1.0f;
        if (lm_n < 24) { lm_kunci[lm_n] = (const void *)tkp[0].v; lm_pos[lm_n][0] = (n < 24 ? lm_isi[n][0] : 0.0f); lm_pos[lm_n][1] = (n < 24 ? lm_isi[n][1] : 0.0f); lm_pos[lm_n][2] = (n < 24 ? lm_isi[n][2] : 0.0f) - lm_zm - 0.10f; lm_n++; }
        mobil_simpan(n_mobil++); zt_nama[n_mobil - 1] = daftar[n][0]; if (!strcmp(daftar[n][0], "copsporthench.bin")) v_putih = (const void *)tkp[0].v; { static const char *cat[3] = { "copmidsize.bin", "copsuv.bin", "copgto.bin" }; for (int c = 0; c < 3; c++) if (!strcmp(daftar[n][0], cat[c])) v_cat[c] = (const void *)tkp[0].v; } if (!strcmp(daftar[n][0], "copsport.bin")) v_polisi = (const void *)tkp[0].v; zt_cetak[n_mobil - 1] = mobil[n_mobil - 1];
    }
    sceKernelDcacheWritebackAll();
    if (!n_mobil) return;
    n_jenis = n_mobil; if (n_mobil > 14) n_mobil = 14; /* traffic aktif */
    mobil_ambil(0); rn_muat(dir); mobil_simpan(0);
    for (int n = 1; n < n_mobil && rn; n++) {
        mobil_ambil(n);
        if (rn_cari(tkx, tky, tkz, sinf(tka), cosf(tka)) > 10.0f) js = -1;
        mobil_simpan(n);
    }
}

/* mode uji (buatan sendiri): tombol BULAT */
static int uji_diam = 0;
static void uji_traffic(float cx, float cy, float kz, float ang) {
    static int dipanggil = 0; dipanggil = !dipanggil; uji_diam = dipanggil;
    for (int n = 0; n < n_mobil; n++) {
        mobil_ambil(n);
        if (uji_diam && n < 5) {
            static const char *pol[5] = { "copsport.bin", "copsporthench.bin", "copmidsize.bin", "copsuv.bin", "copgto.bin" };
            for (int k = 0; k < n_jenis; k++) if (!strcmp(zt_nama[k], pol[n])) {
                const Mobil *m = &zt_cetak[k];
                memcpy(tkp, m->p, sizeof tkp); memcpy(tkt, m->t, sizeof tkt); tknp = m->np; tknt = m->nt;
                tk_massa = m->massa; tk_jari = m->jari; tk_panjang = m->panjang; tk_lebar = m->lebar;
                break;
            }
        }
        if (uji_diam) { /* berderet di depan mobilku, diam */
            float maju = (8.0f + 8.0f * n + (tk_massa > 9000.0f ? 12.0f : 0.0f)) * TSC;
            tkx = cx + sinf(ang) * maju; tky = cy + cosf(ang) * maju; tkz = kz; tanah(tkx, tky, &tkz);
            tka = ang; tkvx = tkvy = tkw = 0.0f; js = -1; henti = ganggu = 0; ex = ey = 0.0f;
            tk_tempel = tk_menempel = tk_lepas = tk_jeda = 0;
        } else if (rn && rn_cari(tkx, tky, tkz, sinf(tka), cosf(tka)) > 10.0f) js = -1;
        mobil_simpan(n);
    }
}

static int load_car(const char *path) {
    FILE *f = fopen(path, "rb");
    if (!f) return 0;
    char m[4];
    unsigned int hd[2], cnt[64];
    int tid[32];
    if (fread(m, 1, 4, f) != 4 || memcmp(m, "MWCR", 4) != 0) { fclose(f); return 0; }
    if (fread(hd, 4, 2, f) != 2 || hd[1] == 0 || hd[1] > 32) { fclose(f); return 0; }
    np = hd[1];
    if (fread(cnt, 4, np * 2, f) != np * 2) { fclose(f); np = 0; return 0; }
    for (unsigned int k = 0; k < np; k++) { parts[k].nv = cnt[2 * k]; parts[k].ni = cnt[2 * k + 1]; parts[k].tex = -1; }
    for (unsigned int k = 0; k < np; k++) {
        parts[k].v = (Vtx *)memalign(16, parts[k].nv * sizeof(Vtx));
        parts[k].i = (unsigned short *)memalign(16, parts[k].ni * 2);
        if (!parts[k].v || !parts[k].i) { fclose(f); np = 0; return 0; }
        fread(parts[k].v, sizeof(Vtx), parts[k].nv, f);
        fread(parts[k].i, 2, parts[k].ni, f);
    }
    for (unsigned int k = 0; k < np; k++) tid[k] = -1;
    fread(tid, 4, np, f);
    for (unsigned int k = 0; k < np; k++) parts[k].tex = tid[k];
    fclose(f);
    sceKernelDcacheWritebackAll();
    return 1;
}

static int load_tex(const char *path) {
    FILE *f = fopen(path, "rb");
    if (!f) return 0;
    char m[4];
    unsigned int n;
    if (fread(m, 1, 4, f) != 4 || memcmp(m, "MWTX", 4) != 0 || fread(&n, 4, 1, f) != 1 || n > 32) { fclose(f); return 0; }
    nt = 0;
    for (unsigned int k = 0; k < n; k++) {
        unsigned int wh[2];
        if (fread(wh, 4, 2, f) != 2) break;
        unsigned int *px = (unsigned int *)memalign(16, wh[0] * wh[1] * 4);
        if (!px) break;
        if (fread(px, 4, wh[0] * wh[1], f) != wh[0] * wh[1]) break;
        texs[k].w = wh[0]; texs[k].h = wh[1]; texs[k].px = px; nt = k + 1;
    }
    fclose(f);
    sceKernelDcacheWritebackAll();
    return 1;
}

int main(int argc, char **argv) {
    scePowerSetClockFrequency(333, 333, 166);
    int t = sceKernelCreateThread("cb", cb_thread, 0x11, 0xFA0, 0, 0);
    if (t >= 0) sceKernelStartThread(t, 0, 0);

    char dir[300], pth[340];
    dir[0] = 0;
    if (argc > 0 && argv[0]) {
        strncpy(dir, argv[0], 255);
        dir[255] = 0;
        char *s = strrchr(dir, '/');
        if (s) s[1] = 0; else dir[0] = 0;
    }
    int ok = 0;
    if (dir[0]) {
        sprintf(pth, "%scar.bin", dir); ok = load_car(pth);
        if (ok) { sprintf(pth, "%stex.bin", dir); load_tex(pth); }
        sprintf(pth, "%slampu.bin", dir); FILE *lf = fopen(pth, "rb");
        if (lf) { if (fread(lampu, 4, 2, lf) != 2) lampu[0] = -1; fclose(lf); }
    }
    if (!ok) { ok = load_car("ms0:/PSP/GAME/MWVIEW/car.bin"); if (ok) load_tex("ms0:/PSP/GAME/MWVIEW/tex.bin"); }
    if (!ok) { ok = load_car("car.bin"); if (ok) load_tex("tex.bin"); }
    if (track_init(dir)) { trk = 1; ok = 1; }
    if (trk) muat_benda();
    if (trk) muat_taksi(dir);
    if (trk) muat_lampu_dunia(dir);
    if (trk) muat_jejak(dir);
    if (trk && np) {
        float zm = 1e9f;
        for (unsigned int k = 0; k < np; k++) for (unsigned int q = 0; q < parts[k].nv; q++)
            if (parts[k].v[q].z < zm) zm = parts[k].v[q].z;
        for (unsigned int k = 0; k < np; k++) for (unsigned int q = 0; q < parts[k].nv; q++) {
            Vtx *v = &parts[k].v[q];
            v->x *= TSC; v->y *= TSC; v->z = (v->z - zm) * TSC;
        }
        sceKernelDcacheWritebackAll();
    }

    unsigned int off = 0;
    void *fbp0 = (void *)off; off += BUF_W * SCR_H * 4;
    void *fbp1 = (void *)off; off += BUF_W * SCR_H * 4;
    void *zbp = (void *)off;

    sceGuInit();
    sceGuStart(GU_DIRECT, list);
    sceGuDrawBuffer(GU_PSM_8888, fbp0, BUF_W);
    sceGuDispBuffer(SCR_W, SCR_H, fbp1, BUF_W);
    sceGuDepthBuffer(zbp, BUF_W);
    sceGuOffset(2048 - (SCR_W / 2), 2048 - (SCR_H / 2));
    sceGuViewport(2048, 2048, SCR_W, SCR_H);
    sceGuDepthRange(65535, 0);
    sceGuScissor(0, 0, SCR_W, SCR_H);
    sceGuEnable(GU_SCISSOR_TEST);
    sceGuDepthFunc(GU_GEQUAL);
    sceGuEnable(GU_DEPTH_TEST);
    sceGuShadeModel(GU_SMOOTH);
    sceGuEnable(GU_CLIP_PLANES);
    sceGuFinish();
    sceGuSync(0, 0);
    sceDisplayWaitVblankStart();
    sceGuDisplay(GU_TRUE);

    SceCtrlData pad;
    sceCtrlSetSamplingCycle(0);
    sceCtrlSetSamplingMode(PSP_CTRL_MODE_ANALOG);
    float ang = 0.0f, dist = 7.5f, pit = trk ? 0.05f : 0.8f;
    float cx = gcx, cy = gcy, cz = gcz;
    int flip = 0, atest = 1, light = 1, rep = 1;
    float lantai_mobil = 0.0f; float kz = 0.0f, kh = 1.95f; float tengok = 0.0f, lirik = 0.0f; float terbang = 0.0f; int kz0 = 0, nabrak = 0; float dongak = 0.0f, guling = 0.0f; float laju = 0.0f, ca = 0.0f; ScePspFVector3 mata = { 0.0f, 0.0f, 0.0f };
    unsigned int prevb = 0;

    for (;;) {
        sceCtrlSetSamplingMode(PSP_CTRL_MODE_ANALOG); sceCtrlPeekBufferPositive(&pad, 1);
        if (pad.Buttons & PSP_CTRL_UP) terbang += 1.0f * TSC;
        if (pad.Buttons & PSP_CTRL_DOWN) terbang -= 1.0f * TSC;
        if (terbang < 0.0f || ((pad.Buttons & PSP_CTRL_UP) && (pad.Buttons & PSP_CTRL_DOWN))) terbang = 0.0f;
        if (terbang > 400.0f * TSC) terbang = 400.0f * TSC;
        if (tengok > 1.0f) tengok = 1.0f;
        if (tengok < -1.0f) tengok = -1.0f;
        unsigned int t0 = sceKernelGetSystemTimeLow();
        if (trk) update_tiles(cx, cy, &cz, &ang);
        f_muat = sceKernelGetSystemTimeLow() - t0; a_muat += f_muat; u0 = sceKernelGetSystemTimeLow();
        if (!trk) ang += 0.01f;
        if (!trk) {
        if (pad.Buttons & PSP_CTRL_LEFT) ang -= 0.05f;
        if (pad.Buttons & PSP_CTRL_RIGHT) ang += 0.05f;
        if (pad.Buttons & PSP_CTRL_CROSS) { dist -= 0.1f; cx += sinf(ang) * SPD; cy += cosf(ang) * SPD; }
        if (pad.Buttons & PSP_CTRL_SQUARE) { dist += 0.1f; cx -= sinf(ang) * SPD; cy -= cosf(ang) * SPD; }
        } else if (hinit && kz0) {
            float a = 0.0f;
            if (pad.Buttons & PSP_CTRL_CROSS) a = laju < 0.0f ? 30.0f : dorong(laju);
            if (pad.Buttons & PSP_CTRL_SQUARE) a = laju > 0.0f ? -1.3f * (26.1f + 0.64f * laju * laju / 1300.0f) : -6.0f;
            /* rem tangan R: rem lebih kuat dari rem kaki, tanpa slip; buatan sendiri */
            if ((pad.Buttons & PSP_CTRL_RTRIGGER) && laju > 0.0f) a = -1.5f * (26.1f + 0.64f * laju * laju / 1300.0f);
            /* licin mulai hujan 20%, penuh saat hujan 100%; rem melemah sampai 25% */
            licin = fminf(1.0f, fmaxf(0.0f, (hujan_deras - 0.2f) / 0.8f)) * (1.0f - hujan_teduh);
            if (a < 0.0f && laju > 0.0f) a *= 1.0f - 0.12f * licin;
            /* drift pelan: R + belok di bawah 50 km/jam, rem ringan agar bisa balik arah */
            int drift = (pad.Buttons & PSP_CTRL_RTRIGGER) && laju > 1.5f && laju < 13.9f && abs((int)pad.Lx - 128) > 60;
            /* masuk bertahap (tidak mendadak di 50 km/jam); br = lepas rem, sk = selip */
            static float br = 0.0f, sk = 0.0f, yaw = 0.0f, gerak = 0.0f;
            br += fmaxf(-0.1f, fminf(0.1f, (drift ? 1.0f : 0.0f) - br));
            sk += fmaxf(-0.05f, fminf(0.025f, (drift ? fminf(1.0f, (13.9f - laju) / 5.6f) : 0.0f) - sk));
            if (drift) { a += (-3.0f - a) * br;
                /* laju ditahan sekitar 20 km/jam agar manuver selesai, tidak berhenti */
                if (laju + a / 30.0f < 5.5f) a = laju > 5.5f ? (5.5f - laju) * 30.0f : 0.001f; }
            int nos = (pad.Buttons & PSP_CTRL_LTRIGGER) && (pad.Buttons & PSP_CTRL_CROSS) && !(pad.Buttons & PSP_CTRL_SQUARE) && laju > -0.1f;
            { float mauk = nos ? 0.3f + 0.7f * fminf(1.0f, fabsf(laju) * 3.6f / 100.0f) : 0.0f; nitro_k += fmaxf(-0.05f, fminf(0.05f, mauk - nitro_k)); }
            a += 5.0f * nitro_k; /* nitro */
            static int luncur = 0; if (nos) luncur = 90; else if (luncur > 0) luncur--;
            laju += a / 30.0f;
            if (a == 0.0f) { laju *= luncur > 0 ? 0.999f : 0.995f; if (fabsf(laju) < 0.3f) laju = 0.0f; }
            if (laju > 105.6f) laju = 105.6f;
            if (laju < -12.0f) laju = -12.0f;
            float belok = 0.064f * laju / (8.0f + fabsf(laju)) * (1.0f / (1.0f + fabsf(laju) / 90.0f)) * 0.65f * (1.0f + 1.0f * fminf(1.0f, fmaxf(0.0f, (22.0f - fabsf(laju)) / 14.0f)));
            static float setir = 0.0f; roda_setir = setir; { int lx = pad.Lx - 128; float mau = lx > 30 ? (lx - 30) / 97.0f : lx < -30 ? (lx + 30) / 97.0f : 0.0f; if (mau < -1.0f) mau = -1.0f; setir += (mau - setir) * (mau == 0.0f ? 0.25f : 0.08f); } { float kj = fabsf(laju) * 3.6f; belok *= kj < 100.0f ? 1.35f : kj < 150.0f ? 1.35f : kj < 200.0f ? 1.35f - 0.05f * (kj - 150.0f) / 50.0f : kj < 300.0f ? 1.3f : 1.3f + 0.12f * fminf(1.0f, (kj - 300.0f) / 80.0f); } belok *= 1.0f - 0.08f * licin; ang += belok * setir;
            /* bobot mobil: putaran dan balik lurusnya lambat */
            yaw += (0.04f * setir * sk - yaw) * 0.07f; if (laju <= 0.0f) yaw = 0.0f; ang += yaw;
            float slip = remainderf(ang - gerak, 6.2831853f);
            /* ekor melebar: belok di atas 100 km/jam saat licin */
            static float lebar = 0.0f;
            lebar += (licin * fminf(1.0f, fmaxf(0.0f, (laju - 27.8f) / 13.9f)) * fminf(1.0f, fmaxf(0.0f, (fabsf(setir) - 0.4f) / 0.4f)) - lebar) * 0.1f;
            selip_hujan = lebar > 0.1f && terbang <= 0.0f;
            slip = laju > 1.5f && fabsf(slip) < 1.5f ? fmaxf(-0.6f, fminf(0.6f, slip * 0.9f * fmaxf(sk, 0.5f * lebar))) : 0.0f;
            gerak = ang - slip; ang = gerak; /* gerak dan tabrakan memakai arah gerak */
            /* R saat analog lurus: mobil nyerong sedikit ke kiri/kanan; buatan sendiri */
            { static int tahan = 0, sisi = 1; if ((pad.Buttons & PSP_CTRL_RTRIGGER) && laju > 8.0f) { if (tahan == 0) sisi = (sceKernelGetSystemTimeLow() >> 4) & 1 ? 1 : -1;
                if (tahan < 20 && fabsf(setir) < 0.1f) ang += 0.008f * sisi; tahan++; } else tahan = 0; }
            
            if (laju != 0.0f) {
                int ns = 1 + (int)(fabsf(laju) / 36.0f); ns = 1;
 for (int sub = 0; sub < ns; sub++) { if (sub && laju == 0.0f) break;
 float arah = laju > 0.0f ? 1.0f : -1.0f, jauh = (2.4f + fabsf(laju) / 30.0f / ns) * TSC;
                float fx = sinf(ang), fy = cosf(ang);
                float zc = (kz - lantai_mobil > 1.2f * TSC && kz - lantai_mobil < 6.0f * TSC ? lantai_mobil + 1.2f * TSC : kz) + 0.7f * TSC;
                int kn = moncong(cx, cy, zc, ang, arah, jauh);
                if (kn) {
                    float ux = fx * arah * jauh, uy = fy * arah * jauh, h1 = kz;
                    tanah(cx + ux * 0.5f, cy + uy * 0.5f, &h1);
                    float h2 = h1; tanah(cx + ux, cy + uy, &h2);
                    if (h1 - kz > 0.1f * TSC && h2 - h1 > -0.1f * TSC) {
                        zc += h2 - kz > 1.5f * TSC ? 1.5f * TSC : h2 - kz;
                        kn = moncong(cx, cy, zc, ang, arah, jauh);
                    }
                }
                if (kn) {
                    float h0 = kz, m15 = 1.5f * TSC;
                    tanah(cx, cy, &h0);
                    float hb = h0; tanah(cx - fx * arah * m15, cy - fy * arah * m15, &hb);
                    float naik = (h0 - hb) * (jauh + TSC) / m15;
                    if (naik > 0.1f * TSC) {
                        float z2 = h0 + 0.7f * TSC + (naik > 1.5f * TSC ? 1.5f * TSC : naik);
                        if (z2 > zc) { zc = z2; kn = moncong(cx, cy, zc, ang, arah, jauh); }
                    }
                }
                if (terbang > 0.0f) kn = 0;
                if (kn) {
                    nabrak = 10;
                    if (fabsf(laju) > 3.0f) { if ((kn & 1) && !(kn & 4)) percik_sisa[0] = 15; if ((kn & 4) && !(kn & 1)) percik_sisa[1] = 15; }
                    int bebas = 0;
                    if (kn != 5 && kn != 7 && !lurus(cx, cy, zc, ang, arah, jauh)) {
                        static const float D[4] = { 0.05f, 0.12f, 0.22f, 0.35f };
                        float s0 = (kn & 4) ? -arah : arah;
                        for (int n = 0; n < 4 && !bebas; n++)
                            for (int c = 0; c < (kn == 2 ? 2 : 1) && !bebas; c++) {
                                float d = (c ? -s0 : s0) * D[n];
                                if (!moncong(cx, cy, zc, ang + d, arah, jauh)) { ang += d; laju *= 1.0f - D[n] * ((kn & 2) ? 1.5f : 0.8f); bebas = 1; }
                            }
                    }
                    if (!bebas) { if (fabsf(laju) > 8.0f) { getar_n = 14; getar_a = fminf(0.7f, 0.2f + fabsf(laju) / 100.0f); } laju = 0.0f; }
                    fx = sinf(ang); fy = cosf(ang);
                }
                cx += fx * laju / 30.0f / ns * TSC; cy += fy * laju / 30.0f / ns * TSC;
                for (int nm = 0; nm < n_mobil; nm++) { /* tabrak traffic: dua kotak 4,5 x 1,8 m */
                    mobil_ambil(nm);
                    int kena = 0;
#define jeda tk_jeda
#define menempel tk_menempel
#define lepas tk_lepas
#define tempel tk_tempel
#define tps tk_tps
#define tpd tk_tpd
#define tpa tk_tpa
#define tpl tk_tpl
#define tplama tk_tplama
                    if (tempel) { /* arah dorongan terkunci saat benturan; laju turun sampai berhenti. Buatan sendiri */
                        tplama -= 8.0f / 30.0f; /* batas laju: turun 8 m/s tiap detik walau gas ditahan */
                        if (laju * tpd > tplama) laju = tpd * fmaxf(0.0f, tplama);
                        float v = fmaxf(0.0f, laju * tpd);
                        float sx = sinf(tpl) * tpd, sy = cosf(tpl) * tpd;
                        int tembok = tabrak(tkx, tky, tkz + 0.6f * TSC, sx * 2.2f * TSC, sy * 2.2f * TSC, 0.0f, 0.0f);
                        if (v < 1.5f || fabsf(remainderf(ang - tpl, 6.2831853f)) > 0.15f || tembok) {
                            tempel = 0; lepas = 20; tkvx = tembok ? 0.0f : sx * fminf(6.0f, v * 0.5f); tkvy = tembok ? 0.0f : sy * fminf(6.0f, v * 0.5f);
                        } else {
                            tkx += sx * v / 30.0f * TSC; tky += sy * v / 30.0f * TSC; tkvx = tkvy = 0.0f;
                            tka += fmaxf(-0.06f, fminf(0.06f, remainderf(tpa - tka, 6.2831853f)));
                        }
                        jeda = 20;
                    }
                    float ax[4] = { sinf(ang), cosf(ang), sinf(tka), cosf(tka) }, ay[4] = { cosf(ang), -sinf(ang), cosf(tka), -sinf(tka) };
                    float dx = tkx - cx, dy = tky - cy, o = 1e9f, nx = 0.0f, ny = 0.0f;
                    for (int k = 0; k < 4; k++) {
                        float r = TSC * (2.25f * fabsf(ax[k] * ax[0] + ay[k] * ay[0]) + tk_panjang * fabsf(ax[k] * ax[2] + ay[k] * ay[2]) + 0.9f * fabsf(ax[k] * ax[1] + ay[k] * ay[1]) + tk_lebar * fabsf(ax[k] * ax[3] + ay[k] * ay[3]));
                        float p = dx * ax[k] + dy * ay[k], ov = r - fabsf(p);
                        if (ov < o) { o = ov; nx = p < 0.0f ? -ax[k] : ax[k]; ny = p < 0.0f ? -ay[k] : ay[k]; }
                    }
                    if (jeda > 0) jeda--;
                    if (lepas > 0 && !tempel) { lepas--; if (o > 0.08f * TSC) o = 0.08f * TSC; } /* sesudah lepas: tumpukan dipisah pelan, tidak melompat */
                    if (o > 0.0f && !tempel && fabsf(tkz - kz - terbang) < 3.0f * TSC) {
                        if (!menempel) { char cp[300]; snprintf(cp, sizeof cp, "%stabrak.txt", tdir); FILE *cf = fopen(cp, "a"); if (cf) { fprintf(cf, "kepala mobil %d berat %.0f jarak %.1f %.1f tinggi %.1f belakang %d pos %.1f %.1f\n", nm, tk_massa, (tkx - cx) / TSC, (tky - cy) / TSC, (tkz - kz - terbang) / TSC, (pad.Buttons & PSP_CTRL_TRIANGLE) != 0, cx, cy); fclose(cf); } }
                        kena = 1;
                        /* posisi mobilku dilihat dari taksi: fa maju, fs samping */
                        float fa = -(dx * ax[2] + dy * ay[2]) / TSC, fs = -(dx * ax[3] + dy * ay[3]) / TSC;
                        int ujung = fabsf(fa) / (2.0f * tk_panjang) > fabsf(fs) / (2.0f * tk_lebar);
                        /* berat (kg) dari ATTRIBUTES.BIN: bmwm3gtre46 1300, traftaxi 1680; rumus buatan sendiri */
                        const float Mp = 1300.0f, Mt = tk_massa, rugi = 1.2f * Mt / (Mp + Mt);
                        /* laju tinggi: sentuhan baru terbaca setelah masuk dalam, hitung posisi satu frame sebelumnya */
                        float am = laju < 0.0f ? -1.0f : 1.0f, mk = (dx * sinf(ang) + dy * cosf(ang)) / TSC * am, sp = (dx * cosf(ang) - dy * sinf(ang)) / TSC;
                        float rl = (laju - (rn && js >= 0 && !henti && fabsf(laju) > 3.0f ? 11.1f * tk_laju : 0.0f) * (hx * sinf(ang) + hy * cosf(ang))) * am;
                        float batas = tk_panjang * fabsf(cosf(ang - tka)) + tk_lebar * fabsf(sinf(ang - tka)) + 0.7f;
                        int tembus = !menempel && jeda == 0 && rl > 3.0f && mk > 0.0f && mk <= batas && mk + rl / 30.0f > batas && fabsf(sp) < (tk_lebar + 0.9f) && fabsf(sinf(ang) * nx + cosf(ang) * ny) < 0.5f;
                        if (tembus) { nx = sinf(ang) * am; ny = cosf(ang) * am; o = (batas + 1.5f - mk) * TSC; }
                        if (tabrak(tkx, tky, tkz + 0.6f * TSC, nx * 2.2f * TSC, ny * 2.2f * TSC, 0.0f, 0.0f)) { cx -= nx * o; cy -= ny * o; }
                        else { float bg = 0.1f; /* taksi berat: hampir tidak tergeser tumpukan kotak */ cx -= nx * o * (1.0f - bg); cy -= ny * o * (1.0f - bg); tkx += nx * o * bg; tky += ny * o * bg; }
                        float jln = rn && js >= 0 && !henti && fabsf(laju) > 3.0f ? 11.1f * tk_laju : 0.0f; /* laju taksi berjalan */
                        float depan = sinf(ang) * nx + cosf(ang) * ny, vn = laju * depan - ((tkvx + hx * jln) * nx + (tkvy + hy * jln) * ny);
                        float bag = fabsf(laju) > 0.5f ? fmaxf(0.0f, vn * depan / laju) : 0.0f; /* bagian lajuku yang terkena */
                        /* kena saat taksi di depan arah gerak: dihitung penuh (pojok juga), lalu taksi menempel */
                        float arahku = laju < 0.0f ? -1.0f : 1.0f;
                        float muka = (dx * sinf(ang) + dy * cosf(ang)) / TSC * arahku, samping = (dx * cosf(ang) - dy * sinf(ang)) / TSC;
                        float rel = (laju - jln * (hx * sinf(ang) + hy * cosf(ang))) * arahku;
                        int tabr = (muka > batas || tembus) && rel > 3.0f;
                        int serempet = !tabr && !tembus && vn > 0.0f && jeda == 0
                            && fabsf(samping) < (tk_lebar + 0.9f) && fabsf(muka) <= batas && rel > 0.5f;
                        if (tabr) { vn = fmaxf(vn, rel); bag = fmaxf(bag, rel / fmaxf(0.5f, fabsf(laju))); }
                        if (serempet) { float r2 = fminf(0.2f, rugi * 0.25f); laju *= 1.0f - r2; jeda = 20; }
                        if (vn > 0.0f && !menempel && jeda == 0 && !serempet) {
                            float kena_v = fabsf(laju) * fminf(1.0f, rugi * bag); /* laju yang hilang: hentakan kamera */
                            if (kena_v > 3.0f) { getar_n = 14; getar_a = fminf(0.7f, 0.2f + kena_v / 40.0f); }
                            laju *= 1.0f - fminf(0.75f, fmaxf(0.03f, rugi * bag)); /* maks 75% supaya masih sempat mendorong */
                            tkw = 0.0f; tkr = 0.0f;
                            if (tabr) { /* mulai menempel; pojok membuat posisinya nyerong. Buatan sendiri */
                                tempel = 1; tps = samping; tpd = arahku; tpl = ang; tplama = fabsf(laju);
                                tpa = tka + fmaxf(-1.0f, fminf(1.0f, samping / (2.0f * tk_lebar))) * 0.45f;
                                tkvx = tkvy = 0.0f;
                            } else { /* serempet: terdorong sedikit */
                                float sd = sqrtf(12.0f * fminf(2.0f, vn * 0.055f) * 2.0f * Mp / (Mp + Mt));
                                tkvx = nx * sd; tkvy = ny * sd;
                            }
                        } else if (vn > 0.0f && laju * depan > 0.0f) laju -= vn * depan * 0.25f;
                        jeda = 20;
                    }
                    menempel = kena || tempel; if (menempel) ganggu = 1;
#undef jeda
#undef menempel
#undef lepas
#undef tempel
#undef tps
#undef tpd
#undef tpa
#undef tpl
#undef tplama
                    if (tk_massa > 9000.0f && trnp) {
                        float tx2, ty2, ta2;
                        gandeng_baca(tkx, tky, tka, &tx2, &ty2, &ta2);
                        float ccx = tx2 + sinf(ta2) * tr_poros + cosf(ta2) * tr_tengah_y;
                        float ccy = ty2 + cosf(ta2) * tr_poros - sinf(ta2) * tr_tengah_y;
                        float ax2[4] = { sinf(ang), cosf(ang), sinf(ta2), cosf(ta2) };
                        float ay2[4] = { cosf(ang), -sinf(ang), cosf(ta2), -sinf(ta2) };
                        float dx2 = ccx - cx, dy2 = ccy - cy, o2 = 1e9f, nx2 = 0.0f, ny2 = 0.0f;
                        for (int k = 0; k < 4; k++) {
                            float r2 = TSC * (2.25f * fabsf(ax2[k]*ax2[0]+ay2[k]*ay2[0]) + 1.2f * fabsf(ax2[k]*ax2[2]+ay2[k]*ay2[2]) + 0.9f * fabsf(ax2[k]*ax2[1]+ay2[k]*ay2[1]) + tr_lebar * fabsf(ax2[k]*ax2[3]+ay2[k]*ay2[3]));
                            float p2 = dx2 * ax2[k] + dy2 * ay2[k], ov2 = r2 - fabsf(p2);
                            if (ov2 < o2) { o2 = ov2; nx2 = p2 < 0.0f ? -ax2[k] : ax2[k]; ny2 = p2 < 0.0f ? -ay2[k] : ay2[k]; }
                        }
                        if (o2 > 0.0f && fabsf(tkz - kz - terbang) < 3.0f * TSC) {
                            { char cp[300]; snprintf(cp, sizeof cp, "%stabrak.txt", tdir); FILE *cf = fopen(cp, "a"); if (cf) { fprintf(cf, "trailer mobil %d berat %.0f jarak %.1f %.1f tinggi %.1f belakang %d pos %.1f %.1f\n", nm, tk_massa, (ccx - cx) / TSC, (ccy - cy) / TSC, (tkz - kz - terbang) / TSC, (pad.Buttons & PSP_CTRL_TRIANGLE) != 0, cx, cy); fclose(cf); } }
                            cx -= nx2 * o2 * 0.9f; cy -= ny2 * o2 * 0.9f;
                            float rugi2 = 1.2f * tk_massa / (1300.0f + tk_massa);
                            laju *= 1.0f - fminf(0.75f, fmaxf(0.03f, rugi2));
                        }
                    }
                    mobil_simpan(nm);
                }
            }
            }
            if (nabrak == 10) slip = 0.0f;
            gerak = ang; ang += slip;
        }
        { if (kh < 0.8f) kh = 0.8f; if (kh > 15.0f) kh = 15.0f; }
        
        if (pad.Buttons & 0) pit += 0.03f;
        if (pad.Buttons & 0) pit -= 0.03f;
        prevb = pad.Buttons;
        if (pit < -1.5f) pit = -1.5f;
        if (pit > 1.5f) pit = 1.5f;

        sceGuStart(GU_DIRECT, list);
        sceGuClearColor(ok ? (nfail_tiles() ? 0xff1c1c70 : 0xff886248) : 0xff0000ff);
        sceGuClearDepth(0);
        sceGuClear(GU_COLOR_BUFFER_BIT | GU_DEPTH_BUFFER_BIT);

        sceGumMatrixMode(GU_PROJECTION);
        sceGumLoadIdentity();
        sceGumPerspective(45.0f, 480.0f / 272.0f, trk ? 0.1f : 0.5f, trk ? 120.0f : 100.0f);
        sceGumMatrixMode(GU_VIEW);
        sceGumLoadIdentity();
        sceGumMatrixMode(GU_MODEL);
        sceGumLoadIdentity();
        sceGumUpdateMatrix();

        if (light) { sceGuEnable(GU_LIGHTING); sceGuEnable(GU_LIGHT0); } else sceGuDisable(GU_LIGHTING);
        ScePspFVector3 ld = { 0.933f, -0.062f, 0.353f };
        sceGuLight(0, GU_DIRECTIONAL, GU_DIFFUSE, &ld);
        sceGuLightColor(0, GU_DIFFUSE, 0xffffffff);
        sceGuAmbient(0xff505050);
        sceGuModelColor(0x00000000, 0xffffffff, 0xffffffff, 0xffffffff);

        sceGuTexMode(GU_PSM_8888, 0, 0, 0);
        sceGuTexFunc(rep ? GU_TFX_REPLACE : GU_TFX_MODULATE, GU_TCC_RGBA);
        sceGuTexFilter(GU_LINEAR, GU_LINEAR);
        sceGuTexWrap(GU_REPEAT, GU_REPEAT);
        sceGuTexScale(1.0f, flip ? -1.0f : 1.0f);
        sceGuTexOffset(0.0f, flip ? 1.0f : 0.0f);
        sceGuAlphaFunc(GU_GREATER, 0x20, 0xff);

        ScePspFVector3 tr = { 0.0f, trk ? 0.0f : -0.6f, trk ? 0.0f : -dist };
        sceGumTranslate(&tr);
        sceGumRotateX(pit);
        sceGumRotateY(ang);
        sceGumRotateX(-GU_PI / 2.0f);
        if (trk) {
            if (hinit) {
                { static unsigned int lama = 0; static float *jl = NULL; static int nj = -1;
                  unsigned int tekan = pad.Buttons & PSP_CTRL_START;
                  if (tekan && !lama) {
                      if (nj < 0) { nj = 0; unsigned int hd[2]; FILE *f = fopen("tiles/jalan.bin", "rb");
                          if (f) { if (fread(hd, 4, 2, f) == 2 && hd[1] <= 100000 && (jl = (float *)malloc(hd[1] * 12))) nj = fread(jl, 12, hd[1], f); fclose(f); } }
                      float best = 1e30f; int bi = -1;
                      for (int i = 0; i < nj; i++) { float dx = jl[3 * i] - cx, dy = jl[3 * i + 1] - cy, dz = (jl[3 * i + 2] - kz) * 4.0f, d = dx * dx + dy * dy + dz * dz; if (d < best) { best = d; bi = i; } }
                      if (bi >= 0) { cx = jl[3 * bi]; cy = jl[3 * bi + 1]; kz = jl[3 * bi + 2]; tanah(cx, cy, &kz); laju = 0.0f; ca = ang; }
                  }
                  lama = tekan; }
                if (!kz0) { kz = spada ? spz : (202.0f - TC[2]) * TSC; if (spada) ang = spang; tanah(cx, cy, &kz); ca = ang; kz0 = 1; }
                static float vz = 0.0f; static int darat = 0; static float vt = 0.0f;
                const float dt = 1.0f / 30.0f, grav = 32.0f;
                float tz = kz; tanah(cx, cy, &tz);
                if (kz - lantai_mobil > 0.5f * TSC && tz > kz + 0.3f * TSC && tz > lantai_mobil + 2.5f * TSC) tz = lantai_mobil;
                lantai_mobil = tz;
                if (nabrak > 0) { nabrak--; if (tz > kz + 0.8f * TSC) tz = kz; }
                int ngebut = fabsf(laju) > 30.0f && !nabrak;
                if (!ngebut && vz > 0.0f) vz = 0.0f;
                float jatuh = kz + (vz - grav * dt) * dt * TSC;
                if (tz >= jatuh - (ngebut ? 0.03f : 0.3f) * TSC) {
                    float naik = (tz - kz) / TSC / dt, batas = 0.25f * fabsf(laju);
                    float maks = !ngebut ? 0.0f : naik > 0.2f * fabsf(laju) ? 6.0f : 1.5f;
                    vt += (fmaxf(0.0f, fminf(naik, 14.0f)) - vt) * 0.4f; if (naik > maks) naik = maks;
                    if (naik < -batas) naik = -batas;
                    vz += (naik - vz) * 0.4f; darat++;
                    static float laju_naik = 0.0f;
                    float kira = kz + laju_naik, sisa = tz - kira;
                    if (fabsf(sisa) > 0.6f * TSC) { kz = tz; laju_naik = 0.0f; }
                    else { kz = kira + 0.35f * sisa; laju_naik += 0.07f * sisa; if (tz - kz > 0.05f * TSC) kz = tz - 0.05f * TSC; }
                } else {
                    /* lepas landas: tinggi sebanding laju x tanjakan, berbanding terbalik bobot */
                    if (darat >= 10 && ngebut && vz > 0.0f) { const float bobot = 1300.0f;
                        float h = fminf(2.1f, 0.18f * vt * (1300.0f / bobot)); vz = sqrtf(2.0f * grav * h); }
                    darat = 0; vz = fminf(vz, sqrtf(2.0f * grav * 2.1f)); vz -= grav * dt; kz = jatuh; }
                if (kz - tz < 0.3f * TSC) {
                    static int giliran = 0; giliran ^= 1;
                    float jr = (giliran ? 1.3f : 0.8f) * TSC;
                    float ax = giliran ? sinf(ang) : -cosf(ang), ay = giliran ? cosf(ang) : sinf(ang);
                    float h1 = kz, h2 = kz;
                    tanah(cx + ax * jr, cy + ay * jr, &h1);
                    tanah(cx - ax * jr, cy - ay * jr, &h2);
                    if (fabsf(h1 - kz) > 0.9f * TSC) h1 = kz;
                    if (fabsf(h2 - kz) > 0.9f * TSC) h2 = kz;
                    float sudut = atan2f(h1 - h2, 2.0f * jr);
                    if (giliran) dongak += (sudut - dongak) * 0.25f; else guling += (sudut - guling) * 0.25f;
                }
                ca += atan2f(sinf(ang - ca), cosf(ang - ca)) * 0.07f; { float d = atan2f(sinf(ang - ca), cosf(ang - ca)); if (d > 0.25f) ca = ang - 0.25f; if (d < -0.25f) ca = ang + 0.25f; }
                { kena_pagar = 0; gerak_benda(cx, cy, kz, ang, &laju); gerak_benda(cx, cy, kz, ang, &laju); }
                { static float puncak = 0.0f, turun = 0.0f, mir = 0.0f, mir_mau = 0.0f, amp = 0.0f; static int getar = 0;
                  float tinggi = (kz - tz) / TSC; int udara = tinggi > 0.3f;
                  if (udara) {
                      if (tinggi > puncak) puncak = tinggi;
                      /* makin tinggi, moncong makin menunduk saat jatuh */
                      turun += (fminf(0.25f, 0.05f * puncak) * (vz < 0.0f ? 1.0f : 0.3f) - turun) * 0.08f;
                      if (kena_pagar && mir_mau == 0.0f) mir_mau = (sceKernelGetSystemTimeLow() >> 4) & 1 ? 0.12f : -0.12f;
                  } else {
                      if (puncak > 0.6f) { getar = 16; amp = fminf(0.02f, 0.006f + 0.003f * puncak); }
                      puncak = 0.0f; mir_mau = 0.0f; turun *= 0.75f;
                  }
                  mir += (mir_mau - mir) * 0.15f;
                  angguk = turun; oleng = mir;
                  if (getar > 0) { angguk += amp * (getar / 16.0f) * ((getar & 1) ? 1.0f : -1.0f); getar--; } }
            }
            static float kdg = 0.0f; kdg += (dongak - kdg) * 0.1f; static int blk0 = 0; { int blk = (pad.Buttons & PSP_CTRL_TRIANGLE) != 0; if (blk != blk0) { kdg = -kdg; blk0 = blk; } if (blk) kdg += (-dongak - dongak) * 0.1f; } static float jk = 6.0f, dk = 6.0f;
            { float kj = fabsf(laju) * 3.6f, mau = kj > 5.0f ? 7.0f : 5.0f;
              if (pad.Buttons & PSP_CTRL_SQUARE) mau = 5.0f;
              int kam_nitro = (pad.Buttons & PSP_CTRL_LTRIGGER) && (pad.Buttons & PSP_CTRL_CROSS) && !(pad.Buttons & PSP_CTRL_SQUARE) && laju > 0.0f && kj > 50.0f;
              if (kam_nitro) mau = 10.0f;
              static float lama = 0.0f; static int kaget = 0, pulih = 0;
              { float v = fabsf(laju); static int hantam = 0; if (lama > 8.0f && lama - v > 1.2f + 0.02f * lama) hantam = 10; if (hantam > 0) { hantam--; if (v < 3.0f) { kaget = 30; pulih = 60; hantam = 0; } } lama = v; }
              float r = kam_nitro ? 0.06f : 0.07f;
              if (kaget > 0) { kaget--; mau = 3.2f; r = 0.3f; } else if (pulih > 0) { pulih--; r = 0.05f; }
              jk += (mau - jk) * r; }
            { static float goyang = 0.0f; float mau = (pad.Buttons & PSP_CTRL_RTRIGGER) && laju > 8.0f ? -0.15f * roda_setir : 0.0f; static float g1 = 0.0f; g1 += (mau - g1) * 0.08f; goyang += (g1 - goyang) * 0.08f;
              lirik = (pad.Buttons & PSP_CTRL_TRIANGLE) ? 3.14159f : goyang; }
            { static float d_kam = 6.0f, d_sah = 6.0f; static int gil_kam = 0;
              if (gil_kam++ % 3 == 0) { d_kam = fminf(jk, d_kam + 1.5f); while (d_kam > 1.0f && moncong(cx, cy, kz + terbang + 0.7f * TSC, ca + lirik, -1.0f, d_kam * TSC)) d_kam -= 0.5f; static float riw[5] = { 6.0f, 6.0f, 6.0f, 6.0f, 6.0f }; riw[gil_kam / 3 % 5] = d_kam; d_sah = d_kam; for (int i = 0; i < 5; i++) d_sah = fmaxf(d_sah, riw[i]); }
              float d = fminf(d_sah, jk);
              if (d < 1.0f) d = 1.0f;
              if (d < dk) dk = d; else dk += (d - dk) * 0.35f; }
            float naik = fmaxf(0.0f, 3.2f - dk);
            float dg = dk; if (getar_n > 0) { dg += 0.16f * getar_a * (getar_n / 14.0f) * ((getar_n & 1) ? 1.0f : -1.0f); getar_n--; }
            ScePspFVector3 ey = { cx - sinf(ca + lirik) * dg * TSC, cy - cosf(ca + lirik) * dg * TSC, kz + (kh + 0.5f * naik - dk * tanf(kdg)) * TSC };
            ScePspFVector3 ce = { cx + sinf(ca + lirik) * naik * TSC, cy + cosf(ca + lirik) * naik * TSC, kz + (1.0f - 6.0f * tanf(pit - 0.05f)) * TSC };
            ScePspFVector3 up = { 0.0f, 0.0f, 1.0f };
            sceGumLoadIdentity();
            sceGumMatrixMode(GU_VIEW);
            sceGumLoadIdentity();
            ey.z += terbang; ce.z += terbang;
            mata = ey; { union { float f; unsigned u; } q; float *m = &mata.x; for (int i = 0; i < 3; i++) { q.f = m[i]; q.u &= 0xFFFFFF00u; m[i] = q.f; } }
            ScePspFVector3 nol = { 0.0f, 0.0f, 0.0f }, arahk = { ce.x - ey.x, ce.y - ey.y, ce.z - ey.z }, geser = { -mata.x, -mata.y, -mata.z };
            if (tengok != 0.0f) { float hr = sqrtf(arahk.x * arahk.x + arahk.y * arahk.y); arahk.z = hr * tanf(atan2f(arahk.z, hr) + tengok); }
            sceGumLookAt(&nol, &arahk, &up); { ScePspFVector3 sisa = { mata.x - ey.x, mata.y - ey.y, mata.z - ey.z }; sceGumTranslate(&sisa); }
            sceGumMatrixMode(GU_MODEL);
            sceGumTranslate(&geser);
        }
        sceGumUpdateMatrix();

        { unsigned int c = sceKernelGetSystemTimeLow() - u0; a_cpu += c; if (st_n && c > c_maks) c_maks = c; } st_draw = 0; st_tri = 0; t0 = sceKernelGetSystemTimeLow();
        if (trk && hinit) { kp_mx = mata.x; kp_my = mata.y; kp_mz = mata.z; kp_arah = ca + lirik; langit(tdir, flip); laut(cx, cy); tinggi_mobil = kz + terbang; draw_tiles(cx, cy, ca + lirik); gambar_tol(cx, cy); bayang_peta(cx, cy, ca + lirik); draw_benda(cx, cy, ca + lirik, mata); lampu_dunia(cx, cy, ca + lirik, mata); sceGuDisable(GU_FOG); }
        f_gambar = sceKernelGetSystemTimeLow() - t0; a_gambar += f_gambar; u0 = sceKernelGetSystemTimeLow();
        if (trk && hinit) {
            sceGuTexMode(GU_PSM_8888, 0, 0, 0);
            sceGuTexFunc(rep ? GU_TFX_REPLACE : GU_TFX_MODULATE, GU_TCC_RGBA);
            ScePspFVector3 pm = { cx - mata.x, cy - mata.y, kz + terbang - mata.z };
            sceGumLoadIdentity();
            sceGumTranslate(&pm);
            sceGumRotateZ(GU_PI / 2.0f - ang);
            sceGumRotateY(-dongak);
            sceGumRotateX(guling); bayangan();
            sceGumRotateY(angguk); sceGumRotateX(oleng);
        }
        for (int pass = 0; pass < 2; pass++) for (unsigned int k = 0; k < (trk && !hinit ? 0 : np); k++) {
            int ti = parts[k].tex; if ((ti == -3) != (pass == 1)) continue; if (ti == -3) { sceGuDisable(GU_LIGHTING); sceGuColor(0x90302018); sceGuEnable(GU_BLEND); sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0); } else { sceGuDisable(GU_BLEND); sceGuEnable(GU_LIGHTING); }
            if (ti >= 0 && ti < (int)nt) {
                sceGuModelColor(0x00000000, 0xffffffff, 0xffffffff, 0xffffffff);
                sceGuEnable(GU_TEXTURE_2D);
                if (atest) sceGuEnable(GU_ALPHA_TEST); else sceGuDisable(GU_ALPHA_TEST);
                sceGuTexFunc(ti == (int)nt - 1 && texs[ti].w == 512 ? GU_TFX_MODULATE : GU_TFX_REPLACE, GU_TCC_RGBA);
                int tj = ti == lampu[0] && lampu[1] >= 0 && lampu[1] < (int)nt && (pad.Buttons & (PSP_CTRL_SQUARE | PSP_CTRL_RTRIGGER)) && laju > 0.5f ? lampu[1] : ti;
                sceGuTexImage(0, texs[tj].w, texs[tj].h, texs[tj].w, texs[tj].px); sceGuTexFlush();
            } else {
                unsigned int c = ti == -2 ? 0xff202020 : ti == -3 ? 0x90302018 : ti == -4 ? 0xff505050 : ti == -5 ? 0xfff0f0f0 : ti == -6 ? 0xff0000d0 : ti == -7 ? 0xff2e302e : 0xffb0b0b0;
                sceGuModelColor(0x00000000, c, c, 0xffffffff);
                sceGuDisable(GU_TEXTURE_2D);
                sceGuDisable(GU_ALPHA_TEST);
            }
            if (ti == -2) gambar_roda(k, laju); else sceGumDrawArray(GU_TRIANGLES,
                GU_TEXTURE_32BITF | GU_NORMAL_32BITF | GU_VERTEX_32BITF | GU_INDEX_16BIT | GU_TRANSFORM_3D,
                parts[k].ni, parts[k].i, parts[k].v);
        }

        if (np && (!trk || hinit)) lampu_mobil(laju < -0.3f);
        tk0 = sceKernelGetSystemTimeLow();
        pl_x = sinf(ang); pl_y = cosf(ang);
        { static int sebar = 0; if (!sebar && rn && trk && hinit) { for (int n = 0; n < n_mobil; n++) mobil[n].js = -1; sebar = 1; } }
        for (int nm = 0; trk && hinit && nm < n_mobil; nm++) { /* traffic */
            mobil_ambil(nm);
            { float v = sqrtf(tkvx * tkvx + tkvy * tkvy); /* taksi meluncur setelah ditabrak */
              if (v > 0.1f) {
                  float mx = tkvx / 30.0f * TSC, my = tkvy / 30.0f * TSC;
                  if (tabrak(tkx, tky, tkz + 0.6f * TSC, mx + tkvx / v * 2.2f * TSC, my + tkvy / v * 2.2f * TSC, 0.0f, 0.0f)) { tkvx *= -0.2f; tkvy *= -0.2f; }
                  else { tkx += mx; tky += my; }
                  float sisa_v = fmaxf(0.0f, v - 0.2f) / v; tkvx *= sisa_v; tkvy *= sisa_v;
              } else tkvx = tkvy = 0.0f;
              { float a0 = tka; tka += tkw / 30.0f; tkx += (sinf(a0) - sinf(tka)) * tkr * TSC; tky += (cosf(a0) - cosf(tka)) * tkr * TSC; } tkw *= 0.92f; if (fabsf(tkw) < 0.01f) tkw = 0.0f; sudah_tanah = 0; if (!uji_diam) { unsigned int s0 = sceKernelGetSystemTimeLow(); tk_laju = sensor_traffic(nm, cx, cy, kz); unsigned int s1 = sceKernelGetSystemTimeLow(); rn_jalan(cx, cy); a_sns += s1 - s0; a_rn += sceKernelGetSystemTimeLow() - s1; } if (!sudah_tanah) { unsigned int h0 = sceKernelGetSystemTimeLow(); tanah(tkx, tky, &tkz); a_tnh += sceKernelGetSystemTimeLow() - h0; } }
            /* polisi padat: sesudah bergerak, badannya tidak boleh masuk ke mobilku */
            { const void *v0 = (const void *)tkp[0].v;
              if ((v0 == v_polisi || v0 == v_putih || v0 == v_cat[0] || v0 == v_cat[1] || v0 == v_cat[2]) && fabsf(tkz - kz - terbang) < 3.0f * TSC) {
                  float ax[4] = { sinf(ang), cosf(ang), sinf(tka), cosf(tka) }, ay[4] = { cosf(ang), -sinf(ang), cosf(tka), -sinf(tka) };
                  float dx = tkx - cx, dy = tky - cy, o = 1e9f, nx = 0.0f, ny = 0.0f;
                  for (int k = 0; k < 4; k++) {
                      float r = TSC * (2.25f * fabsf(ax[k] * ax[0] + ay[k] * ay[0]) + tk_panjang * fabsf(ax[k] * ax[2] + ay[k] * ay[2]) + 0.9f * fabsf(ax[k] * ax[1] + ay[k] * ay[1]) + tk_lebar * fabsf(ax[k] * ax[3] + ay[k] * ay[3]));
                      float q = dx * ax[k] + dy * ay[k], ov = r - fabsf(q);
                      if (ov < o) { o = ov; nx = q < 0.0f ? -ax[k] : ax[k]; ny = q < 0.0f ? -ay[k] : ay[k]; }
                  }
                  o -= 0.03f * TSC; /* sisakan sentuhan supaya tabrakan tetap terbaca */
                  if (o > 0.0f) {
                      if (tabrak(tkx, tky, tkz + 0.6f * TSC, nx * 2.2f * TSC, ny * 2.2f * TSC, 0.0f, 0.0f)) { cx -= nx * o; cy -= ny * o; }
                      else { tkx += nx * o; tky += ny * o; ex += nx * o; ey += ny * o; }
                      tk_kv = fminf(tk_kv, fabsf(laju));
                  }
              } }
            { const void *v0 = (const void *)tkp[0].v; /* polisi tidak menembus mobil lain */
              if (v0 == v_polisi || v0 == v_putih || v0 == v_cat[0] || v0 == v_cat[1] || v0 == v_cat[2])
                  for (int m = 0; m < n_mobil; m++) {
                      if (m == nm || fabsf(mobil[m].z - tkz) > 3.0f * TSC) continue;
                      float dx = tkx - mobil[m].x, dy = tky - mobil[m].y;
                      if (dx * dx + dy * dy > 100.0f * TSC * TSC) continue;
                      float ax[4] = { sinf(mobil[m].a), cosf(mobil[m].a), sinf(tka), cosf(tka) }, ay[4] = { cosf(mobil[m].a), -sinf(mobil[m].a), cosf(tka), -sinf(tka) };
                      float o = 1e9f, nx = 0.0f, ny = 0.0f;
                      for (int k = 0; k < 4; k++) {
                          float r = TSC * (mobil[m].panjang * fabsf(ax[k] * ax[0] + ay[k] * ay[0]) + tk_panjang * fabsf(ax[k] * ax[2] + ay[k] * ay[2]) + mobil[m].lebar * fabsf(ax[k] * ax[1] + ay[k] * ay[1]) + tk_lebar * fabsf(ax[k] * ax[3] + ay[k] * ay[3]));
                          float q = dx * ax[k] + dy * ay[k], ov = r - fabsf(q);
                          if (ov < o) { o = ov; nx = q < 0.0f ? -ax[k] : ax[k]; ny = q < 0.0f ? -ay[k] : ay[k]; }
                      }
                      if (o > 0.0f && !tabrak(tkx, tky, tkz + 0.6f * TSC, nx * 2.2f * TSC, ny * 2.2f * TSC, 0.0f, 0.0f)) {
                          o = fminf(o, 0.12f * TSC); tkx += nx * o; tky += ny * o; ex += nx * o; ey += ny * o; tk_kv *= 0.9f;
                      }
                  } }
            const int semi = tk_massa > 9000.0f && trnp;
            g0 = sceKernelGetSystemTimeLow();
            static float hm[NMOBIL]; hm[nm] += (miring_traffic(tka) - hm[nm]) * 0.15f;
            for (int g = 0; g < 1 + semi; g++) {
            float ta = tka, tx = tkx, ty = tky, tz = tkz;
            if (g) {
                gandeng(tkx, tky, tka, &tx, &ty, &ta);
                mobil_simpan(nm);
                memcpy(tkp, trp, sizeof tkp); memcpy(tkt, trt, sizeof tkt); tknp = trnp; tknt = trnt;
                tk_jari = tr_jari; tk_ra = tr_ra; tk_lx = tr_lx; tk_ly = tr_ly;
            }
            
            { /* culling traffic */
                ScePspFMatrix4 mv, mp;
                sceGumMatrixMode(GU_VIEW); sceGumStoreMatrix(&mv);
                sceGumMatrixMode(GU_PROJECTION); sceGumStoreMatrix(&mp);
                sceGumMatrixMode(GU_MODEL);
                float px = tx - mata.x, py = ty - mata.y, pz = tz - mata.z, R = 12.0f * TSC;
                float vx = mv.x.x * px + mv.y.x * py + mv.z.x * pz + mv.w.x;
                float d = -(mv.x.z * px + mv.y.z * py + mv.z.z * pz + mv.w.z);
                if (px * px + py * py > 900.0f * TSC * TSC && (d < -R || fabsf(vx) * mp.x.x - d > R * sqrtf(mp.x.x * mp.x.x + 1.0f))) continue;
            }
            
            int st = sceGuGetAllStatus();
            sceGuEnable(GU_DEPTH_TEST); sceGuEnable(GU_LIGHTING); sceGuDisable(GU_BLEND); sceGuDisable(GU_ALPHA_TEST); sceGuDepthMask(GU_FALSE);
            sceGuTexMode(GU_PSM_8888, 0, 0, 0); sceGuTexFunc(GU_TFX_REPLACE, GU_TCC_RGBA); sceGuTexScale(1.0f, 1.0f); sceGuTexOffset(0.0f, 0.0f);
            float pit = hm[nm];
            if (g) { /* depan ikut sambungan truk, roda ikut jalan */
                float zk = tkz - 2.75f * TSC * tanf(pit), za = zk;
                tanah(tx + sinf(ta) * tr_poros, ty + cosf(ta) * tr_poros, &za);
                static float hl[NMOBIL];
                float lo = pit - 0.07f, hi = pit + 0.07f;
                float mau = fmaxf(lo, fminf(hi, atanf((zk - za) / (tr_kp - tr_poros))));
                hl[nm] += (mau - hl[nm]) * 0.15f;
                pit = fmaxf(lo, fminf(hi, hl[nm]));
                tz = zk - tr_kp * tanf(pit);
            }
            ScePspFVector3 tp = { tx - mata.x, ty - mata.y, tz - mata.z };
            sceGumMatrixMode(GU_MODEL); sceGumPushMatrix(); sceGumLoadIdentity(); sceGumTranslate(&tp); sceGumRotateZ(GU_PI / 2.0f - ta); sceGumRotateY(-pit);
            int kaca_pol = (const void *)tkp[0].v == v_polisi || (const void *)tkp[0].v == v_putih || (const void *)tkp[0].v == v_cat[0] || (const void *)tkp[0].v == v_cat[1] || (const void *)tkp[0].v == v_cat[2];
 for (int lw = 0; lw <= kaca_pol; lw++) for (unsigned int k = 0; k < tknp; k++) {
                int ti = tkp[k].tex; if (kaca_pol && (ti == -3) != (lw == 1)) continue;
                if (ti >= 0 && ti < (int)tknt) {
                    sceGuModelColor(0x00000000, 0xffffffff, 0xffffffff, 0xffffffff);
                    sceGuEnable(GU_TEXTURE_2D);
                    sceGuTexFunc(GU_TFX_MODULATE, GU_TCC_RGBA); if ((const void *)tkp[0].v == v_putih || (const void *)tkp[0].v == v_cat[0] || (const void *)tkp[0].v == v_cat[1] || (const void *)tkp[0].v == v_cat[2]) sceGuModelColor(0x00000000, 0xffbfbfbf, 0xffbfbfbf, 0); else sceGuModelColor(0x00666666, 0, 0, 0); sceGuTexImage(0, tkt[ti].w, tkt[ti].h, tkt[ti].w, tkt[ti].px); sceGuTexFlush();
                } else {
                    unsigned int c = ti == -2 ? 0xff202020 : ti == -3 ? 0xff50391e : 0xff787878;
                    sceGuModelColor(0x00000000, c, c, 0xff000000);
                    sceGuDisable(GU_TEXTURE_2D);
                }
                if (ti >= 0 && ti == (int)tknt - 1) { sceGuDisable(GU_LIGHTING); sceGuColor(0xff666666); sceGuEnable(GU_ALPHA_TEST); }
                else { sceGuEnable(GU_LIGHTING); sceGuDisable(GU_ALPHA_TEST); }
 if (kaca_pol) { if (lw == 1) { sceGuDisable(GU_LIGHTING); sceGuDisable(GU_TEXTURE_2D); sceGuEnable(GU_BLEND); sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0); sceGuDepthMask(GU_TRUE); sceGuColor(0xb01c1612); } else { sceGuDisable(GU_BLEND); sceGuDepthMask(GU_FALSE); } }
                if (ti >= 0 && ti == (int)tknt - 1) { /* roda berputar (buatan sendiri): ban = tekstur terakhir, separuh indeks depan lalu belakang */
                    /* sudut roda per mobil: tk_ra, tk_lx, tk_ly */
                    float maju = ((tx - tk_lx) * sinf(ta) + (ty - tk_ly) * cosf(ta)) / TSC; tk_lx = tx; tk_ly = ty;
                    tk_ra = fmodf(tk_ra + fmaxf(-0.44f, fminf(0.44f, maju / tk_jari)), 2.0f * GU_PI);
                    int ng = 2; /* 3 gandar bila tiap sepertiga indeks selebar satu roda */
                    if (tkp[k].ni % 9 == 0) {
                        ng = 3;
                        for (int h = 0; h < 3; h++) {
                            unsigned int nh = tkp[k].ni / 3; unsigned short *ix = tkp[k].i + h * nh;
                            float x0 = 1e9f, x1 = -1e9f, z0 = 1e9f, z1 = -1e9f;
                            { unsigned int r0 = sceKernelGetSystemTimeLow(); const float *kt = kotak_roda(tkp[k].v, ix, nh); x0 = kt[0]; x1 = kt[1]; z0 = kt[2]; z1 = kt[3]; a_rda += sceKernelGetSystemTimeLow() - r0; }
                            if (x1 - x0 > 1.3f * (z1 - z0)) ng = 2;
                        }
                    }
                    for (int h = 0; h < ng; h++) {
                        unsigned int nh = tkp[k].ni / ng; unsigned short *ix = tkp[k].i + h * nh;
                        float x0 = 1e9f, x1 = -1e9f, z0 = 1e9f, z1 = -1e9f;
                        { unsigned int r0 = sceKernelGetSystemTimeLow(); const float *kt = kotak_roda(tkp[k].v, ix, nh); x0 = kt[0]; x1 = kt[1]; z0 = kt[2]; z1 = kt[3]; a_rda += sceKernelGetSystemTimeLow() - r0; }
                        ScePspFVector3 pr = { (x0 + x1) * 0.5f, 0.0f, (z0 + z1) * 0.5f }, bl = { -pr.x, 0.0f, -pr.z };
                        if (h == 0 && fabsf(tk_setir) > 0.01f) { roda_depan(tkp[k].v, ix, nh, &pr, tk_ra, tk_setir); continue; } sceGumPushMatrix(); sceGumTranslate(&pr); sceGumRotateY(tk_ra); sceGumTranslate(&bl);
                        sceGumDrawArray(GU_TRIANGLES, GU_TEXTURE_32BITF | GU_NORMAL_32BITF | GU_VERTEX_32BITF | GU_INDEX_16BIT | GU_TRANSFORM_3D, nh, ix, tkp[k].v);
                        sceGumPopMatrix();
                    }
                } else sceGumDrawArray(GU_TRIANGLES, GU_TEXTURE_32BITF | GU_NORMAL_32BITF | GU_VERTEX_32BITF | GU_INDEX_16BIT | GU_TRANSFORM_3D, tkp[k].ni, tkp[k].i, tkp[k].v);
            }
 sceGuDisable(GU_BLEND); sceGuDepthMask(GU_FALSE);
            if (tp.x * tp.x + tp.y * tp.y < 1600.0f * TSC * TSC) lampu_traffic();
                sceGumPopMatrix(); sceGumUpdateMatrix();
            sceGuSetAllStatus(st);
            }
            a_gbr += sceKernelGetSystemTimeLow() - g0;
            if (semi) { tr_ra = tk_ra; tr_lx = tk_lx; tr_ly = tk_ly; } else mobil_simpan(nm);
        }
        p_u = sceKernelGetSystemTimeLow(); a_mbl += p_u - u0; a_trf += p_u - tk0;
        if (trk && hinit) cerah();
        if (trk && hinit) sore();
        if (trk && hinit) kabur(laju, nitro_k);
        if (trk && hinit) ban(pad.Buttons, cx, cy, kz, ang, laju, terbang, mata);
        if (trk && hinit) { percik(cx - mata.x, cy - mata.y, kz + terbang - mata.z, ang); }
        a_efk += sceKernelGetSystemTimeLow() - p_u;
        if (trk && hinit) { /* mobil bayangan nitro */
            static float nb = 0.0f;
            nb = nitro_k;
            {
                static float lp[2][3]; static int siap = 0, jml[2];
                if (!siap) {
                    
                    for (unsigned int k = 0; k < np; k++) {
                        if (parts[k].tex != lampu[0] || lampu[0] < 0) continue;
                        for (unsigned int q = 0; q < parts[k].nv; q++) {
                            float x = parts[k].v[q].x, y = parts[k].v[q].y, z = parts[k].v[q].z;
                            if (x > 0.0f || fabsf(y) < 0.25f * TSC) continue;
                            int t = y > 0.0f; lp[t][0] += x; lp[t][1] += y; lp[t][2] += z; jml[t]++;
                        }
                    }
                    if (jml[0] && jml[1]) for (int t = 0; t < 2; t++) for (int c = 0; c < 3; c++) lp[t][c] /= jml[t];
                    siap = jml[0] && jml[1] ? 1 : -1;
                }
                if (siap == 1) {
                    float w[2][3], az = GU_PI / 2.0f - ang, ay = -dongak;
                    for (int t = 0; t < 2; t++) {
                        float x = lp[t][0], y = lp[t][1], z = lp[t][2];
                        float y1 = y * cosf(guling) - z * sinf(guling), z1 = y * sinf(guling) + z * cosf(guling);
                        float x2 = x * cosf(ay) + z1 * sinf(ay), z2 = z1 * cosf(ay) - x * sinf(ay);
                        w[t][0] = cx + x2 * cosf(az) - y1 * sinf(az);
                        w[t][1] = cy + x2 * sinf(az) + y1 * cosf(az);
                        w[t][2] = kz + terbang + z2;
                    }
                    jejak(w, mata.x, mata.y, mata.z, (pad.Buttons & PSP_CTRL_LTRIGGER) && (pad.Buttons & PSP_CTRL_CROSS) && !(pad.Buttons & (PSP_CTRL_RTRIGGER | PSP_CTRL_SQUARE)) ? 1.0f : 0.0f);
                }
            }
            if (0 && nb > 0.0f) {
                static unsigned short *ekor_i[32]; static unsigned int ekor_n[32]; static int ekor_siap = 0;
                if (!ekor_siap) { /* hanya segitiga bagian belakang mobil */
                    float lo = 1e9f, hi = -1e9f;
                    for (unsigned int k = 0; k < np; k++) for (unsigned int q = 0; q < parts[k].nv; q++) { float x = parts[k].v[q].x; if (x < lo) lo = x; if (x > hi) hi = x; }
                    float batas = lo + 0.28f * (hi - lo);
                    for (unsigned int k = 0; k < np; k++) {
                        ekor_i[k] = (unsigned short *)memalign(16, parts[k].ni * 2); ekor_n[k] = 0;
                        if (!ekor_i[k]) continue;
                        for (unsigned int q = 0; q + 2 < parts[k].ni; q += 3) {
                            unsigned short *t3 = parts[k].i + q;
                            if (parts[k].v[t3[0]].x + parts[k].v[t3[1]].x + parts[k].v[t3[2]].x < 3.0f * batas)
                                for (int e = 0; e < 3; e++) ekor_i[k][ekor_n[k]++] = t3[e];
                        }
                    }
                    sceKernelDcacheWritebackAll(); ekor_siap = 1;
                }
                int st = sceGuGetAllStatus();
                sceGuEnable(GU_DEPTH_TEST); sceGuEnable(GU_BLEND); sceGuEnable(GU_LIGHTING); sceGuDisable(GU_FOG); sceGuDepthMask(GU_TRUE);
                sceGuTexMode(GU_PSM_8888, 0, 0, 0); sceGuTexFunc(rep ? GU_TFX_REPLACE : GU_TFX_MODULATE, GU_TCC_RGBA); sceGuTexScale(1.0f, 1.0f); sceGuTexOffset(0.0f, 0.0f);
                for (int h = 4; h >= 1; h--) {
                    unsigned int t = (unsigned int)((0.40f - 0.08f * h) * 255.0f * nb * (h == 1 ? 1.0f : fminf(1.0f, fmaxf(0.0f, (nb - 0.3f) / 0.7f))));
                    sceGuBlendFunc(GU_ADD, GU_FIX, GU_FIX, t * 0x010101u, (255u - t) * 0x010101u);
                    ScePspFVector3 pm = { cx - mata.x, cy - mata.y, kz + terbang - mata.z }, mundur = { -0.25f * h * nb * TSC, 0.0f, 0.0f };
                    sceGumMatrixMode(GU_MODEL); sceGumLoadIdentity(); sceGumTranslate(&pm);
                    sceGumRotateZ(GU_PI / 2.0f - ang); sceGumRotateY(-dongak); sceGumRotateX(guling); sceGumTranslate(&mundur);
                    for (unsigned int k = 0; k < np; k++) {
                        int ti = parts[k].tex; if (ti == -3 || !ekor_n[k]) continue;
                        if (ti >= 0 && ti < (int)nt) {
                            sceGuModelColor(0x00000000, 0xffffffff, 0xffffffff, 0xffffffff);
                            sceGuEnable(GU_TEXTURE_2D);
                            sceGuTexImage(0, texs[ti].w, texs[ti].h, texs[ti].w, texs[ti].px);
                        } else {
                            unsigned int c = ti == -2 ? 0xff202020 : ti == -4 ? 0xff505050 : ti == -5 ? 0xfff0f0f0 : ti == -6 ? 0xff0000d0 : ti == -7 ? 0xff2e302e : 0xffb0b0b0;
                            sceGuModelColor(0x00000000, c, c, 0xffffffff);
                            sceGuDisable(GU_TEXTURE_2D);
                        }
                        sceGumDrawArray(GU_TRIANGLES, GU_TEXTURE_32BITF | GU_NORMAL_32BITF | GU_VERTEX_32BITF | GU_INDEX_16BIT | GU_TRANSFORM_3D, ekor_n[k], ekor_i[k], parts[k].v);
                    }
                }
                sceGuDepthMask(GU_FALSE);
                sceGuSetAllStatus(st);
            }
        }
        if (trk && hinit) {
            static int hitung = 0, atap = 0;
            if (hujan_deras > 0.0f && ++hitung >= 6) { hitung = 0; atap = ada_atap(cx, cy, kz + terbang); }
            hujan_teduh += fmaxf(-1.0f / 15.0f, fminf(1.0f / 15.0f, (atap ? 1.0f : 0.0f) - hujan_teduh));
            hujan(pad.Buttons, laju);
        }
    p_u = sceKernelGetSystemTimeLow();
    if (trk && hinit && !hud2(laju)) speedo(laju);
        if (trk && hinit) hud(cx, cy, kz, ang, a_cpu, f_gambar, f_gpu, st_draw, st_tri);
        a_hud += sceKernelGetSystemTimeLow() - p_u;
        sceGuFinish();
        t0 = sceKernelGetSystemTimeLow();
        sceGuSync(0, 0);
        a_lain += t0 - u0; f_gpu = sceKernelGetSystemTimeLow() - t0; a_gpu += f_gpu;
        { static int bulat_lalu = 0; int bulat = (pad.Buttons & PSP_CTRL_CIRCLE) != 0;
          if (trk && hinit && bulat && !bulat_lalu) uji_traffic(cx, cy, kz, ang);
          bulat_lalu = bulat; }
        if (trk && ++st_n > 30 && (pad.Buttons & PSP_CTRL_SELECT)) {
            { char tp[300]; snprintf(tp, sizeof tp, "%stengok.txt", tdir); FILE *tf = fopen(tp, "w"); if (tf) { fprintf(tf, "%.3f", tengok); fclose(tf); } }
            char lp[300]; snprintf(lp, sizeof lp, "%slog.txt", tdir);
            FILE *lf = fopen(lp, "a");
            if (lf) { fprintf(lf, "muat %u gambar %u gpu %u draw %u tri %u pos %.3f %.3f %.3f %.2f telat %u maks %u m %u g %u p %u ke %u cpu %u lain %u cmaks %u mobil %u efek %u hud %u jatah %u belum %u trf %u sns %u rn %u gbr %u rda %u tnh %u\n", a_muat / st_n, a_gambar / st_n, a_gpu / st_n, st_draw, st_tri, cx, cy, cz, ang, telat, mdt, mm, mg, mp, mi, a_cpu / st_n, a_lain / st_n, c_maks, a_mbl / st_n, a_efk / st_n, a_hud / st_n, a_jatah, a_belum, a_trf / st_n, a_sns / st_n, a_rn / st_n, a_gbr / st_n, a_rda / st_n, a_tnh / st_n); fclose(lf); }
            {
                char sp[300]; snprintf(sp, sizeof sp, "%.*sspawn.txt", (int)strlen(tdir) - 6, tdir);
                FILE *sf = fopen(sp, "w");
                if (sf) { fprintf(sf, "%.3f %.3f %.3f %.2f\n", cx, cy, kz, ang); fclose(sf); }
            }
            st_n = a_cpu = a_lain = a_muat = a_gambar = a_gpu = telat = mdt = c_maks = a_mbl = a_efk = a_hud = a_jatah = a_belum = a_trf = a_sns = a_rn = a_gbr = a_rda = a_tnh = 0;
        }
        { static unsigned int vl = 0; do sceDisplayWaitVblankStart(); while (sceDisplayGetVcount() - vl < 2); vl = sceDisplayGetVcount(); }
        sceGuSwapBuffers();
        { static unsigned int lalu = 0; unsigned int kini = sceKernelGetSystemTimeLow(), dt = kini - lalu;
          if (lalu && trk) { if (st_n && dt > 40000) telat++; if (st_n && dt > mdt) { mdt = dt; mm = f_muat; mg = f_gambar; mp = f_gpu; mi = st_n; } }
          lalu = kini; }
    }
    return 0;
}
