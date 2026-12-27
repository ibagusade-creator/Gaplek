import sys
H='/data/data/com.termux/files/home/'
pm=H+'NFSMW-PSP/main.c';pe=H+'e10.py'
s=open(pm).read();e=open(pe).read()
if 'muat_benda' in s or 'BENDA=' in e: sys.exit('BATAL, sudah dipatch')
kode='''typedef struct { unsigned int m; float mt[9], p[3], r, z0, z1; } BRec;
typedef struct { BRec a; float x, y, z, vx, vy, vz, yaw, tum, wt, hp; int kena; } Benda;
typedef struct { unsigned int np; TPart *p; unsigned int *tid; } BMod;
static BMod *bm; static Benda *bd; static unsigned int nbm = 0, nbd = 0;
static int besar(const BRec *a) { return a->r > 2.5f * TSC || a->z1 - a->z0 > 6.0f * TSC; }
static void tegak(Benda *b) { b->x = b->a.p[0]; b->y = b->a.p[1]; b->z = b->a.p[2]; b->tum = b->yaw = 0.0f; b->kena = 0; b->hp = 0.0f; }
static void muat_benda(void) {
    char pth[300], mg[4]; unsigned int hd[2], h[3];
    snprintf(pth, sizeof pth, "%sbenda.bin", tdir);
    FILE *f = fopen(pth, "rb");
    if (!f) return;
    if (fread(mg, 1, 4, f) != 4 || memcmp(mg, "MWBD", 4) || fread(hd, 4, 2, f) != 2 || hd[0] > 256 || hd[1] > 6000) { fclose(f); return; }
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
        if (bd[nbd].a.m < nbm) { tegak(&bd[nbd]); nbd++; }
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
            if (fabsf(dx) > 8.0f || fabsf(dy) > 8.0f) continue;
            if (b->z + b->a.z0 > kz + 1.5f * TSC || b->z + b->a.z1 < kz + 0.1f * TSC) continue;
            float r = b->a.r / TSC; if (r > 1.2f) r = 1.2f;
            float lon = dx * fx + dy * fy, lat = dx * fy - dy * fx, v = *laju;
            if (fabsf(lon) > 2.4f + r || fabsf(lat) > 0.95f + r || fabsf(v) < 0.5f) continue;
            float sisi = lat >= 0.0f ? 1.0f : -1.0f;
            if (besar(&b->a)) {
                float arah = v > 0.0f ? 1.0f : -1.0f;
                b->kena = 2; b->wt = 0.4f; b->hp = b->a.z0; b->yaw = atan2f(fx * arah, -fy * arah);
                *laju *= 0.65f;
            } else {
                b->kena = 1; b->hp = 0.5f * (b->a.z0 + b->a.z1);
                b->vx = fx * v * 1.15f + fy * sisi * 3.0f; b->vy = fy * v * 1.15f - fx * sisi * 3.0f;
                b->vz = 3.0f + fabsf(v) * 0.1f; b->wt = 4.0f + fabsf(v) * 0.15f; b->yaw = atan2f(b->vx, -b->vy);
                *laju *= r < 0.5f ? 0.94f : 0.87f;
            }
        } else if (b->kena == 1) {
            b->vz -= 9.8f / 60.0f;
            b->x += b->vx / 60.0f * TSC; b->y += b->vy / 60.0f * TSC; b->z += b->vz / 60.0f * TSC;
            b->tum += b->wt / 60.0f;
            if (b->z < b->a.p[2] && b->vz < 0.0f) {
                b->z = b->a.p[2]; b->vz *= -0.3f; b->vx *= 0.6f; b->vy *= 0.6f; b->wt *= 0.6f;
                if (b->vz < 1.0f) {
                    float setengah = 0.5f * (b->a.z1 - b->a.z0);
                    b->kena = 3; b->tum = GU_PI / 2.0f;
                    b->z = b->a.p[2] + b->a.z0 + (setengah < b->a.r ? setengah : b->a.r) - b->hp;
                }
            }
        } else if (b->kena == 2) {
            b->wt += 2.5f / 60.0f; b->tum += b->wt / 60.0f;
            if (b->tum >= GU_PI / 2.0f) { b->tum = GU_PI / 2.0f; b->kena = 3; }
        }
    }
}
static void draw_benda(float cx, float cy, float ang, ScePspFVector3 mata) {
    float fx = sinf(ang), fy = cosf(ang);
    sceGuDisable(GU_LIGHTING);
    for (unsigned int k = 0; k < nbd; k++) {
        Benda *b = &bd[k];
        float dx = b->x - cx, dy = b->y - cy, jauh = besar(&b->a) ? 20.0f : 7.5f;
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

static int exit_cb(int a'''
B="^XO_(TRAFFICCONE|ROADSIGN|PHONE|BUSSHELTER|PARKBENCH|PARKINGBOOTH|PARKINGMETER|HYDRANT|NEWSPAPER|GARBAGE|TRASHCAN|CRASHBARREL|WATERBARREL|OILBARREL|BARREL|BOLLARD|TOLLBOOTH|DONUT|SIGNHARDHAT|SIGNBLOCK|BEACHSCAFFOLD|ROSEWATERTOWER|IF_WATERTOWER|CAMPUS_BREAKDOOR|CT_CAMPUSSMACKTREE)|^XS_(SCAFFOLD|STOPSIGN)|SAPLING|SMACK"
lama="if kat not in URUT or 'TRACKBARRIER' in M[hs[0]][0]: continue"
def ganti(t,daftar):
    for a,b in daftar:
        if t.count(a)!=1: sys.exit('BATAL, titik sisip %d kali: %s'%(t.count(a),a[:50]))
    for a,b in daftar: t=t.replace(a,b)
    return t
s=ganti(s,[
('static int exit_cb(int a',kode),
('    if (track_init(dir)) { trk = 1; ok = 1; }\n','    if (track_init(dir)) { trk = 1; ok = 1; }\n    if (trk) muat_benda();\n'),
('ca += atan2f(sinf(ang - ca), cosf(ang - ca)) * 0.07f;\n','ca += atan2f(sinf(ang - ca), cosf(ang - ca)) * 0.07f;\n                gerak_benda(cx, cy, kz, ang, &laju);\n'),
('if (trk && hinit) draw_tiles(cx, cy, ca);','if (trk && hinit) { draw_tiles(cx, cy, ca); draw_benda(cx, cy, ca, mata); }'),
('11.0f * (1.0f - laju / 75.0f)','22.0f * (1.0f - laju / 90.0f)')])
e=ganti(e,[(lama,"if kat not in URUT or 'TRACKBARRIER' in M[hs[0]][0] or re.search(BENDA,M[hs[0]][0]): continue"),
("URUT={'TRN':0,","BENDA="+repr(B)+"\nURUT={'TRN':0,")])
compile(e,pe,'exec')
open(pm,'w').write(s);open(pe,'w').write(e);print('benda terpental dipasang')
