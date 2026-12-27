import re,sys
s=open('main.c').read()
def P(x): return r'\s*'.join(map(re.escape,re.findall(r'\w+|[^\w\s]',x)))
def ganti(pola,f):
    global s
    n=len(re.findall(pola,s,re.S))
    if n!=1: sys.exit('GAGAL (%d): %s'%(n,pola[:60]))
    s=re.sub(pola,f,s,flags=re.S)
ganti(P('TPart p[32];'),lambda m:'TPart p[256]; unsigned int tid[256];')
ganti(P('static int load_tile(')+'.*?(?='+P('static int track_init')+')',lambda m:r'''typedef struct { unsigned int h; unsigned short w, ht; unsigned int f; void *px; } CTex;
static CTex *ct;
static unsigned int nct = 0;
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
            if (!t->px || fread(t->px, 1, h[3], f) != h[3]) break;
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
static int load_tile(const char *path, Slot *s) {
    FILE *f = fopen(path, "rb");
    if (!f) return 0;
    char m[4]; unsigned int hd[2], cnt[512];
    if (fread(m, 1, 4, f) != 4 || memcmp(m, "MWCR", 4) != 0 || fread(hd, 4, 2, f) != 2 || hd[0] != 2 || hd[1] == 0 || hd[1] > 256) { fclose(f); return 0; }
    unsigned int n = hd[1];
    if (fread(cnt, 4, n * 2, f) != n * 2) { fclose(f); return 0; }
    for (unsigned int k = 0; k < n; k++) { s->p[k].nv = cnt[2 * k]; s->p[k].ni = cnt[2 * k + 1]; s->p[k].v = NULL; s->p[k].i = NULL; }
    s->np = n;
    for (unsigned int k = 0; k < n; k++) {
        s->p[k].v = (TVtx *)memalign(16, s->p[k].nv * sizeof(TVtx));
        s->p[k].i = (unsigned short *)memalign(16, s->p[k].ni * 2);
        if (!s->p[k].v || !s->p[k].i) { fclose(f); free_slot(s); return 0; }
        fread(s->p[k].v, sizeof(TVtx), s->p[k].nv, f);
        fread(s->p[k].i, 2, s->p[k].ni, f);
    }
    if (fread(s->tid, 4, n, f) != n) memset(s->tid, 0, sizeof s->tid);
    fclose(f);
    sceKernelDcacheWritebackAll();
    return 1;
}
''')
ganti(P('if (!ntle) continue;'),lambda m:m.group(0)+'\n        load_city(c[a]);')
ganti(P('if (!p->v || !p->i) continue;'),lambda m:m.group(0)+'''
            CTex *tx = cari_tex(sl->tid[k]);
            if (tx) {
                sceGuEnable(GU_TEXTURE_2D);
                sceGuEnable(GU_ALPHA_TEST);
                sceGuTexMode(tx->f == 34 ? GU_PSM_DXT1 : GU_PSM_DXT3, 0, 0, 0);
                sceGuTexFunc(GU_TFX_MODULATE, GU_TCC_RGBA);
                sceGuTexImage(0, tx->w, tx->ht, tx->w, tx->px);
            } else {
                sceGuDisable(GU_TEXTURE_2D);
                sceGuDisable(GU_ALPHA_TEST);
            }''')
open('main.c','w').write(s)
print('OK')
