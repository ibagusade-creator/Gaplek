import csv,re,struct,zipfile,os,sys
sys.path.insert(0,os.path.expanduser('~'))
import numpy as np,t2,e10
E=e10.E
V_='/storage/emulated/0/IDM/PSP/GAME/MWVIEW/tiles/'
p=E('~/NFSMW-PSP/main.c');s=open(p).read()
a='static void draw_benda(float cx';b='draw_tiles(cx, cy, ca); draw_benda('
assert 'bayang_peta' not in s,'GAGAL: sudah pernah dipasang'
assert s.count(a)==1 and s.count(b)==1,'GAGAL: titik sisip tidak pas'
base={int(m.group(1)):int(l.split()[1]) for l in open(E('~/mw_list.txt')) for m in [re.search(r'ZZDATA(\d+)\.BIN',l,re.I)] if m}
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='4b91a993'][0]
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
f.seek((base[int(r[1])]+int(r[2]))*2048);A=f.read(int(r[3]));T=t2.olah(A)[1]
Z=zipfile.ZipFile(E('~/penempatan.zip'));sec=Z.read('sections.bin')
M={int(x['hash'],16):x for x in csv.DictReader(Z.read('models.csv').decode().splitlines()) if x['nama'].upper().startswith('SHD')}
Cc=np.array(open(E('~/tiles/tiles.txt')).readline().split()[1:4],float)
tex={};texd=[];cache={};sel={};lihat=set();ntri=0;p_=0;n=0
def masker(h):
    if h in tex: return tex[h]
    i=None
    if h in T and T[h][2]==36:
        w,ht,_,d,_,_=T[h]
        bw,bh=(w+3)//4,(ht+3)//4
        x=np.frombuffer(d,'u1',bw*bh*16).reshape(-1,16)[:,:8]
        al=np.stack([x&15,x>>4],2).reshape(bh,bw,4,4).swapaxes(1,2).reshape(bh*4,bw*4)[:ht,:w]
        if w>=128 and ht>=128 and w%128==0 and ht%128==0:
            al=al.reshape(128,ht//128,128,w//128).mean((1,3))
        else:
            al=al[np.arange(128)*ht//128][:,np.arange(128)*w//128]
        al=np.rint(al).astype('u1')
        i=len(texd);texd.append((al[:,0::2]|(al[:,1::2]<<4)).tobytes())
    tex[h]=i
    return i
def pasang(h,m,pv):
    global ntri
    if h not in cache:
        o=int(M[h]['objek']);cache[h]=e10.model(A[o:o+int(M[h]['panjang'])])[1]
    for W,tri,th in cache[h]:
        i=masker(th)
        if i is None: continue
        P=W[:,3:6].astype(float)@m+pv
        R=np.zeros(len(W),[('uv','<f4',2),('c','<u4'),('p','<f4',3)])
        R['uv']=W[:,0:2];R['c']=np.frombuffer(W[:,2].tobytes(),'<u4')
        R['p']=(P-Cc+[0,0,0.06])*0.05
        X=R[tri];c=np.floor(X['p'][:,:,:2].mean(1)/5.0).astype(int)
        u,inv=np.unique(c,axis=0,return_inverse=True);inv=inv.ravel()
        for k in range(len(u)):
            G=X[inv==k]
            sel.setdefault((int(u[k][0]),int(u[k][1])),{}).setdefault(i,[]).append(G.ravel())
        ntri+=len(tri)
while p_<len(sec):
    d=[]
    for k in range(4):
        l=struct.unpack_from('<I',sec,p_)[0];d.append(sec[p_+4:p_+4+l]);p_+=4+l
    O=d[1][len(d[1])%72:];I=d[2][len(d[2])%64:]
    for q in range(0,len(I),64):
        t=I[q:q+64];h=struct.unpack_from('<I',O,72*struct.unpack_from('<H',t,62)[0]+28)[0]
        key=(h,t[:24],t[32:44])
        if h not in M or key in lihat: continue
        lihat.add(key)
        pasang(h,np.frombuffer(t,'<i2',9,44).reshape(3,3)/8192,np.array(struct.unpack_from('<3f',t,32)))
        n+=1
        if n%1000==0: print('bayangan',n,flush=True)
assert sel and texd,'GAGAL: tidak ada bayangan'
x0=min(k[0] for k in sel);y0=min(k[1] for k in sel)
nx=max(k[0] for k in sel)-x0+1;ny=max(k[1] for k in sel)-y0+1
assert nx*ny<200000,'GAGAL: petak %d x %d'%(nx,ny)
awal=4+12+8+8*nx*ny
grid=np.zeros((nx*ny,2),'<u4');badan=[];o=awal+8192*len(texd);besar=0
for (x,y),g in sorted(sel.items()):
    hd=[];vs=[]
    for i,L in g.items():
        X=np.concatenate(L)
        for k in range(0,len(X),60000):
            hd.append(struct.pack('<2I',i,len(X[k:k+60000])));vs.append(X[k:k+60000].tobytes())
    c=struct.pack('<I',len(hd))+b''.join(hd)+b''.join(vs)
    grid[(y-y0)*nx+(x-x0)]=(o,len(c));o+=len(c);badan.append(c);besar=max(besar,len(c))
assert besar<1000000,'GAGAL: petak terlalu besar %d'%besar
for d_ in (E('~/tiles/'),V_):
    with open(d_+'bayang.bin','wb') as w:
        w.write(b'MWBY'+struct.pack('<3I2f',nx,ny,len(texd),x0*5.0,y0*5.0)+grid.tobytes()+b''.join(texd)+b''.join(badan))
F=r'''static void bayang_peta(float cx, float cy, float ang) {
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
'''
s=s.replace(a,F+a).replace(b,'draw_tiles(cx, cy, ca); bayang_peta(cx, cy, ca); draw_benda(')
open(p,'w').write(s)
print('OK bayang segitiga',ntri,'tekstur',len(texd),'MB %.1f'%(o/1e6),'petak maks KB',besar//1024)
