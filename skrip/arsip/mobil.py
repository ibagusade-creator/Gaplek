import sys
p='/data/data/com.termux/files/home/NFSMW-PSP/main.c'
s=open(p).read()
if 'static void tanah' in s: sys.exit('BATAL, sudah dipatch')
tanah='''static void tanah(float x, float y, float *z) {
    float tw = TT * TSC, bawah = -1e30f, atas = 1e30f, batas = *z + 1.0f * TSC;
    for (int s = 0; s < MAXS; s++) {
        if (sls[s].e < 0) continue;
        TEnt *t = &tle[sls[s].e];
        if (t->lv != 0) continue;
        if (fabsf(((t->tx + TX0 + 0.5f) * TT - TC[0]) * TSC - x) > 0.8f * tw) continue;
        if (fabsf(((t->ty + TY0 + 0.5f) * TT - TC[1]) * TSC - y) > 0.8f * tw) continue;
        for (unsigned int k = 0; k < sls[s].np; k++) {
            TPart *p = &sls[s].p[k];
            for (unsigned int i = 0; i + 2 < p->ni; i += 3) {
                TVtx *a = &p->v[p->i[i]], *b = &p->v[p->i[i + 1]], *c = &p->v[p->i[i + 2]];
                if ((a->x > x && b->x > x && c->x > x) || (a->x < x && b->x < x && c->x < x)) continue;
                if ((a->y > y && b->y > y && c->y > y) || (a->y < y && b->y < y && c->y < y)) continue;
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

static int exit_cb(int a'''
skala='''    if (track_init(dir)) { trk = 1; ok = 1; }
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
'''
kamera='''            if (hinit) {
                if (!kz0) { kz = (202.0f - TC[2]) * TSC; kz0 = 1; }
                tanah(cx, cy, &kz);
            }
            ScePspFVector3 ey = { cx - sinf(ang) * 6.0f * TSC, cy - cosf(ang) * 6.0f * TSC, kz + kh * TSC };
            ScePspFVector3 ce = { cx, cy, kz + (1.0f - 6.0f * tanf(pit - 0.05f)) * TSC };
'''
mobil='''        if (trk && hinit) {
            sceGuTexMode(GU_PSM_8888, 0, 0, 0);
            sceGuTexFunc(rep ? GU_TFX_REPLACE : GU_TFX_MODULATE, GU_TCC_RGBA);
            ScePspFVector3 pm = { cx, cy, kz };
            sceGumLoadIdentity();
            sceGumTranslate(&pm);
            sceGumRotateZ(GU_PI / 2.0f - ang);
        }
        for (int pass = 0; pass < 2; pass++) for (unsigned int k = 0; k < (trk && !hinit ? 0 : np); k++) {'''
ganti=[
('static int exit_cb(int a',tanah),
('    if (track_init(dir)) { trk = 1; ok = 1; }\n',skala),
('    int flip = 0, atest = 1, light = 1, rep = 1;\n','    int flip = 0, atest = 1, light = 1, rep = 1;\n    float kz = 0.0f, kh = 2.2f; int kz0 = 0;\n'),
('if (ay > 40 || ay < -40) cz -= SPD * ay / 128.0f; }','if (ay > 40 || ay < -40) kh -= 0.1f * ay / 128.0f; if (kh < 0.8f) kh = 0.8f; if (kh > 15.0f) kh = 15.0f; }'),
('''            ScePspFVector3 ey = { cx, cy, cz };
            ScePspFVector3 ce = { cx + sinf(ang) * cosf(pit), cy + cosf(ang) * cosf(pit), cz - sinf(pit) };
''',kamera),
('        for (int pass = 0; pass < 2; pass++) for (unsigned int k = 0; k < (trk ? 0 : np); k++) {',mobil)]
for a,b in ganti:
    if s.count(a)!=1: sys.exit('BATAL, titik sisip %d kali: %s'%(s.count(a),a[:50]))
for a,b in ganti: s=s.replace(a,b)
open(p,'w').write(s);print('mobil dipasang')
