import shutil,os
H='/data/data/com.termux/files/home/'
pe=H+'e10.py';pm=H+'NFSMW-PSP/main.c';e=open(pe).read();s=open(pm).read()
assert 'tol.bin' not in e and 'gambar_tol' not in s,'GAGAL: sudah pernah dipasang'
a="if mn.split('_')[0] in ('SHD','PAN','RFL') or 'TRACKBARRIER' in mn or mn=='XB_WALKWAY_1B_00': continue\n"
b="Cc=np.array((4222.398438,3430.005859,133.847565),np.float32)\n"
c="shutil.rmtree(OUT,ignore_errors=True);os.makedirs(OUT)\n"
d="parts=[];rc=set();"
f='static void draw_tiles(float cx';g='draw_tiles(cx, cy, ca); bayang_peta'
assert all(e.count(x)==1 for x in (a,b,c,d)) and all(s.count(x)==1 for x in (f,g)),'GAGAL: titik sisip tidak pas'
e=e.replace(d,d+"tol=set();")
e=e.replace(a,a+"            if mn.startswith('TRN_CT_PROPS_HIGHWAY1') and ps and min(float(W[:,5].min()) for W,_,_ in ps)>100: tol.update(id(W) for W,_,_ in ps)\n")
e=e.replace(b,b+"""    TL=[x for x in parts if id(x[0]) in tol];parts=[x for x in parts if id(x[0]) not in tol]
""")
e=e.replace(c,c+"""    G=[]
    for W,tri,h in TL:
        V=W[tri.ravel()].copy();V[:,3:6]=(V[:,3:6]-Cc)*SC
        for i in range(0,len(V),30000): G.append((h,V[i:i+30000]))
    assert len(G)<=1024,'GAGAL: potongan tol terlalu banyak %d'%len(G)
    with open(OUT+'/tol.bin','wb') as w:
        w.write(b'MWTL'+struct.pack('<I',len(G)))
        for h,V in G:
            lo=V[:,3:5].min(0);hi=V[:,3:5].max(0)
            w.write(struct.pack('<4f2I',lo[0],hi[0],lo[1],hi[1],h,len(V))+V.astype('<f4').tobytes())
    print('tol potongan',len(G),'segitiga',sum(len(V) for _,V in G)//3)
""")
C='''static void gambar_tol(float cx, float cy) {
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
'''
s=s.replace(f,C+f).replace(g,'draw_tiles(cx, cy, ca); gambar_tol(cx, cy); bayang_peta')
shutil.copy(pe,H+'e10_sebelum_tol.py')
if not os.path.exists(H+'tiles_sebelum_tol'): shutil.copytree(H+'tiles',H+'tiles_sebelum_tol')
open(pe,'w').write(e);open(pm,'w').write(s)
print('OK tol')
