import re,shutil
H='/data/data/com.termux/files/home/'
pe=H+'e10.py';pm=H+'NFSMW-PSP/main.c';e=open(pe).read();s=open(pm).read()
assert 'jalan_w' not in e and 'tol_g' not in s,'GAGAL: sudah pernah dipasang'
def satu(t,a):
    assert t.count(a)==1,'GAGAL: titik sisip tidak pas: '+a[:50]
a="    print('kontainer jalan',len(rc),'bagian',len(parts),flush=True)\n"
b="    TL=[x for x in parts if id(x[0]) in tol];parts=[x for x in parts if id(x[0]) not in tol]\n"
c="assert len(G)<=1024,"
for x in (a,b,c): satu(e,x)
e=e.replace(a,a+"    jalan_w={id(W) for W,_,_ in parts}\n")
e=e.replace(b,"""    TL=[];P2=[]
    for W,tri,h in parts:
        z=W[tri,5]
        m=z.min(1)>70 if id(W) in jalan_w else np.full(len(tri),z.min()>70)
        if m.any(): TL.append((W,tri[m],h))
        if not m.all(): P2.append((W,tri[~m],h))
    parts=P2
""")
e=e.replace(c,"assert len(G)<=4096,")
f='static void gambar_tol(float cx, float cy) {'
g='    static int siap = 0; static unsigned int ng = 0; static TL g[1024]; static TVtx *v[1024];\n'
h='    typedef struct { float x0, x1, y0, y1; unsigned int h, n; } TL;\n'
i='ng <= 1024'
j='    int dekat = 0;\n'
k='    if (!dekat) return;\n'
l='        CTex *tx = cari_tex(g[i].h);\n'
m='    if (bawah > -1e29f) *z = bawah;\n'
for x in (f,g,h,i,j,k,l,m): satu(s,x)
p=s.index(j);q=s.index(k)+len(k)
s=s[:p]+'    int tinggi = tinggi_mobil > -3.2f; /* mobil di atas 70 m */\n'+s[q:]
s=s.replace(l,'''        float dx = cx < g[i].x0 ? g[i].x0 - cx : cx > g[i].x1 ? cx - g[i].x1 : 0.0f;
        float dy = cy < g[i].y0 ? g[i].y0 - cy : cy > g[i].y1 ? cy - g[i].y1 : 0.0f;
        float r = tinggi ? 100.0f : 20.0f; /* 2000 m di atas, 400 m di bawah */
        if (dx * dx + dy * dy > r * r) continue;
'''+l)
s=s.replace(h,'').replace(g,'    static int siap = 0;\n    unsigned int ng = tol_n; TL *g = tol_g; TVtx **v = tol_v;\n')
s=s.replace(i,'ng <= 4096').replace('if (i == ng) { sceKernelDcacheWritebackAll(); siap = 1; }','if (i == ng) { sceKernelDcacheWritebackAll(); siap = 1; tol_n = ng; }')
s=s.replace(f,'typedef struct { float x0, x1, y0, y1; unsigned int h, n; } TL;\nstatic TL tol_g[4096]; static TVtx *tol_v[4096]; static unsigned int tol_n = 0;\n'+f)
s=s.replace(m,'''    if (*z > -4.5f) for (unsigned int k = 0; k < tol_n; k++) {
        const TL *g = &tol_g[k];
        if (g->x0 > x || g->x1 < x || g->y0 > y || g->y1 < y) continue;
        for (unsigned int i = 0; i + 2 < g->n; i += 3) {
            const TVtx *a = &tol_v[k][i], *b = a + 1, *c = a + 2;
            if ((a->x > x && b->x > x && c->x > x) || (a->x < x && b->x < x && c->x < x)) continue;
            if ((a->y > y && b->y > y && c->y > y) || (a->y < y && b->y < y && c->y < y)) continue;
            float d = (b->y - c->y) * (a->x - c->x) + (c->x - b->x) * (a->y - c->y);
            if (fabsf(d) < 1e-7f) continue;
            float u = ((b->y - c->y) * (x - c->x) + (c->x - b->x) * (y - c->y)) / d;
            float w = ((c->y - a->y) * (x - c->x) + (a->x - c->x) * (y - c->y)) / d;
            if (u < -0.001f || w < -0.001f || u + w > 1.001f) continue;
            float h = u * a->z + w * b->z + (1.0f - u - w) * c->z;
            if (h <= batas) { if (h > bawah) bawah = h; }
            else if (h < atas) atas = h;
        }
    }
'''+m)
shutil.copy(pe,H+'e10_sebelum_tinggi.py')
open(pe,'w').write(e);open(pm,'w').write(s)
print('OK tinggi')
