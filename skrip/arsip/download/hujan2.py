# hujan2.py : garis hujan diganti butiran air RAINDROP asli. Jalankan di ~/NFSMW-PSP
SUMBER = '/storage/emulated/0/Gapleknfs/tetes_gbr.bin'
TUJUAN = '/storage/emulated/0/IDM/PSP/GAME/MWVIEW/tiles/rintik.bin'

BARU = r'''/* hujan: butiran air RAINDROP asli di layar, SEGITIGA untuk nyala/mati */
static void *rintik_px(void) {
    static int siap = 0; static unsigned char *p = NULL;
    if (!siap) {
        siap = -1;
        char q[300]; snprintf(q, sizeof q, "%srintik.bin", tdir);
        FILE *f = fopen(q, "rb");
        if (f) { p = (unsigned char *)memalign(16, 4096); if (p && fread(p, 1, 4096, f) == 4096) { sceKernelDcacheWritebackAll(); siap = 1; } fclose(f); }
    }
    return siap == 1 ? p : NULL;
}
static void hujan(unsigned int tombol, float laju) {
    static int nyala = 0, tekan = 0; static float t = 0.0f;
    int kini = (tombol & PSP_CTRL_TRIANGLE) != 0;
    if (kini && !tekan) nyala = !nyala;
    tekan = kini;
    if (!nyala) return;
    typedef struct { unsigned int c; short x, y, z; } RV;
    typedef struct { short u, v; unsigned int c; short x, y, z; } TV;
    enum { N = 40, S = 10 };
    t += (1.0f + fabsf(laju) / 140.0f) / 30.0f;
    RV *g = (RV *)sceGuGetMemory(2 * sizeof(RV));
    g[0] = (RV){ 0x60302018, 0, 0, 0 }; g[1] = (RV){ 0x60302018, 480, 272, 0 };
    int st = sceGuGetAllStatus();
    sceGuDisable(GU_TEXTURE_2D); sceGuDisable(GU_DEPTH_TEST); sceGuDisable(GU_LIGHTING); sceGuDisable(GU_ALPHA_TEST); sceGuDisable(GU_CULL_FACE); sceGuDisable(GU_FOG);
    sceGuEnable(GU_BLEND); sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0);
    sceGuDrawArray(GU_SPRITES, GU_COLOR_8888 | GU_VERTEX_16BIT | GU_TRANSFORM_2D, 2, 0, g);
    void *px = rintik_px();
    if (px) {
        TV *v = (TV *)sceGuGetMemory(N * S * 3 * sizeof(TV)), *o = v;
        for (int i = 0; i < N; i++) {
            unsigned int h = (unsigned int)(i + 1) * 2654435761u;
            float umur = 1.2f + (float)((h >> 7) % 200) / 100.0f;
            float w = t / umur + (float)((h >> 3) % 100) / 100.0f;
            unsigned int ke = (unsigned int)w;
            float f = w - (float)ke;
            unsigned int a = (unsigned int)(255.0f * (f < 0.08f ? f / 0.08f : (1.0f - f) / 0.92f));
            unsigned int r = (h ^ (ke * 2246822519u)) * 3266489917u;
            float x = (float)((r >> 4) % 480), y = (float)((r >> 16) % 272) + f * 10.0f;
            float rad = 6.0f + (float)((r >> 11) % 12);
            float u = 10.0f + (float)((r >> 2) % 44), q = 10.0f + (float)((r >> 22) % 44);
            for (int s = 0; s < S; s++) {
                float s0 = 6.2831853f * s / S, s1 = 6.2831853f * (s + 1) / S;
                *o++ = (TV){ (short)u, (short)q, (a << 24) | 0xffffff, (short)x, (short)y, 0 };
                *o++ = (TV){ (short)(u + 9.0f * cosf(s0)), (short)(q + 9.0f * sinf(s0)), 0x00ffffff, (short)(x + rad * cosf(s0)), (short)(y + rad * 1.25f * sinf(s0)), 0 };
                *o++ = (TV){ (short)(u + 9.0f * cosf(s1)), (short)(q + 9.0f * sinf(s1)), 0x00ffffff, (short)(x + rad * cosf(s1)), (short)(y + rad * 1.25f * sinf(s1)), 0 };
            }
        }
        sceGuEnable(GU_TEXTURE_2D);
        sceGuTexMode(GU_PSM_DXT3, 0, 0, 0); sceGuTexFunc(GU_TFX_MODULATE, GU_TCC_RGBA); sceGuTexImage(0, 64, 64, 64, px);
        sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_FIX, 0, 0xffffff);
        for (int k = 0; k < 2; k++)
            sceGuDrawArray(GU_TRIANGLES, GU_TEXTURE_16BIT | GU_COLOR_8888 | GU_VERTEX_16BIT | GU_TRANSFORM_2D, o - v, 0, v);
        sceGuBlendFunc(GU_ADD, GU_SRC_ALPHA, GU_ONE_MINUS_SRC_ALPHA, 0, 0);
    }
    sceGuSetAllStatus(st);
}
'''

d = open(SUMBER, 'rb').read()
assert len(d) == 8192, 'GAGAL: tetes_gbr.bin tidak lengkap'
# urutan blok DXT3 Xbox -> PSP
o = b''.join(d[q+12:q+16] + d[q+8:q+12] + d[q:q+8] for q in range(4096, 8192, 16))
s = open('main.c').read()
a = s.find('/* hujan + angin, SEGITIGA')
b = s.find('typedef struct { unsigned int c; short x, y, z; } HudV;')
assert 0 <= a < b, 'GAGAL: bagian hujan lama tidak ketemu'
open(TUJUAN, 'wb').write(o)
open('main.c', 'w').write(s[:a] + BARU + s[b:])
print('OK butiran air')
