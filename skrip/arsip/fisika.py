import sys
p='/data/data/com.termux/files/home/NFSMW-PSP/main.c'
s=open(p).read()
if 'static int tabrak' in s: sys.exit('BATAL, sudah dipatch')
fungsi='''static int tabrak(float x, float y, float z, float dx, float dy, float lx, float ly) {
    float tw = TT * TSC, r = fabsf(dx) + fabsf(dy) + fabsf(lx) + fabsf(ly);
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
                if ((a->x > x + r && b->x > x + r && c->x > x + r) || (a->x < x - r && b->x < x - r && c->x < x - r)) continue;
                if ((a->y > y + r && b->y > y + r && c->y > y + r) || (a->y < y - r && b->y < y - r && c->y < y - r)) continue;
                if ((a->z > z && b->z > z && c->z > z) || (a->z < z && b->z < z && c->z < z)) continue;
                float ax = b->x - a->x, ay = b->y - a->y, az = b->z - a->z;
                float bx = c->x - a->x, by = c->y - a->y, bz = c->z - a->z;
                float nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx;
                if (nz * nz > 0.25f * (nx * nx + ny * ny + nz * nz)) continue;
                float qx = dy * bz, qy = -dx * bz, qz = dx * by - dy * bx;
                float det = ax * qx + ay * qy + az * qz;
                if (fabsf(det) < 1e-9f) continue;
                for (int j = -1; j <= 1; j++) {
                    float ox = x + j * lx - a->x, oy = y + j * ly - a->y, oz = z - a->z;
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

static int exit_cb(int a'''
def blok(awal,akhir):
    i=s.find(awal);j=s.find(akhir)
    if s.count(awal)!=1 or s.count(akhir)!=1 or j<i: sys.exit('BATAL, blok: '+awal[:50])
    return s[i:j+len(akhir)]
lama=blok('        if (pad.Buttons & PSP_CTRL_LEFT) ang -= 0.05f;\n','cy -= cosf(ang) * SPD; }\n')
gerak='        if (!trk) {\n'+lama+'''        } else if (hinit && kz0) {
            float a = 0.0f;
            if (pad.Buttons & PSP_CTRL_CROSS) a = laju < 0.0f ? 30.0f : 11.0f * (1.0f - laju / 75.0f);
            if (pad.Buttons & PSP_CTRL_SQUARE) a = laju > 0.0f ? -30.0f : -6.0f;
            laju += a / 60.0f;
            if (a == 0.0f) { laju *= 0.992f; if (fabsf(laju) < 0.3f) laju = 0.0f; }
            if (laju > 70.0f) laju = 70.0f;
            if (laju < -12.0f) laju = -12.0f;
            float belok = 0.032f * laju / (8.0f + fabsf(laju)) * (1.0f / (1.0f + fabsf(laju) / 90.0f)) * 1.6f;
            if (pad.Buttons & PSP_CTRL_LEFT) ang -= belok;
            if (pad.Buttons & PSP_CTRL_RIGHT) ang += belok;
            if (laju != 0.0f) {
                float arah = laju > 0.0f ? 1.0f : -1.0f, jauh = (2.4f + fabsf(laju) / 60.0f) * TSC;
                float fx = sinf(ang), fy = cosf(ang);
                if (tabrak(cx, cy, kz + 0.7f * TSC, fx * arah * jauh, fy * arah * jauh, fy * 0.9f * TSC, -fx * 0.9f * TSC)) laju = 0.0f;
                cx += fx * laju / 60.0f * TSC; cy += fy * laju / 60.0f * TSC;
            }
        }
'''
ganti=[
('static int exit_cb(int a',fungsi),
(lama,gerak),
('float kz = 0.0f, kh = 2.2f; int kz0 = 0;','float kz = 0.0f, kh = 2.2f; int kz0 = 0; float laju = 0.0f, ca = 0.0f;'),
('''                if (!kz0) { kz = (202.0f - TC[2]) * TSC; kz0 = 1; }
                tanah(cx, cy, &kz);
''','''                if (!kz0) { kz = (202.0f - TC[2]) * TSC; tanah(cx, cy, &kz); ca = ang; kz0 = 1; }
                float tz = kz; tanah(cx, cy, &tz); kz += (tz - kz) * 0.3f;
                ca += atan2f(sinf(ang - ca), cosf(ang - ca)) * 0.07f;
'''),
('cx - sinf(ang) * 6.0f * TSC, cy - cosf(ang) * 6.0f * TSC','cx - sinf(ca) * 6.0f * TSC, cy - cosf(ca) * 6.0f * TSC'),
('if (trk && hinit) draw_tiles(cx, cy, ang);','if (trk && hinit) draw_tiles(cx, cy, ca);')]
for a,b in ganti:
    if s.count(a)!=1: sys.exit('BATAL, titik sisip %d kali: %s'%(s.count(a),a[:50]))
for a,b in ganti: s=s.replace(a,b)
open(p,'w').write(s);print('fisika dasar dipasang')
