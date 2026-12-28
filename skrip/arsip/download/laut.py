import csv,re,struct,zipfile,os,sys
sys.path.insert(0,os.path.expanduser("~"))
import e10
import numpy as np
E=e10.E
V='/storage/emulated/0/IDM/PSP/GAME/MWVIEW/tiles/'
base={int(m.group(1)):int(l.split()[1]) for l in open(E('~/mw_list.txt')) for m in [re.search(r'ZZDATA(\d+)\.BIN',l,re.I)] if m}
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='4b91a993'][0]
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
f.seek((base[int(r[1])]+int(r[2]))*2048);A=f.read(int(r[3]))
Cc=np.array(open(E('~/tiles/tiles.txt')).readline().split()[1:4],float)
blok={};pos=[l for l in open(V+'log.txt') if ' pos ' in l]
q=np.array(pos[-1].split(' pos ')[1].split()[:2],float)*20+Cc[:2] if pos else None
kena=False;nama=set()
def pecah(t):
    e=[np.hypot(*(t[(i+1)%3,6:8]-t[i,6:8])) for i in range(3)]
    i=int(np.argmax(e))
    if e[i]<=120:
        c=np.floor(t[:,6:8].mean(0)/400).astype(int);blok.setdefault((int(c[0]),int(c[1])),[]).append(t);return
    a,b,c=t[i],t[(i+1)%3],t[(i+2)%3];m=(a+b)/2
    pecah(np.array([a,m,c]));pecah(np.array([m,b,c]))
for x in csv.DictReader(zipfile.ZipFile(E('~/penempatan.zip')).read('models.csv').decode().splitlines()):
    n=x['nama'].upper()
    if n not in ('TRN_OCEAN_A','TRN_OCEAN_B') or n in nama: continue
    nama.add(n);o=int(x['objek'])
    for W,tri,h in e10.model(A[o:o+int(x['panjang'])])[1]:
        col=np.frombuffer(W[:,2].tobytes(),'<u1').reshape(-1,4)
        X=np.c_[W[:,0:2],col,W[:,3:6]].astype(float)
        for t in X[tri]:
            if q is not None:
                a,b,c=t[:,6:8];d=lambda p,s:(p[0]-q[0])*(s[1]-q[1])-(p[1]-q[1])*(s[0]-q[0])
                s=[d(a,b),d(b,c),d(c,a)]
                if min(s)>=0 or max(s)<=0: kena=True
            pecah(t)
assert len(nama)==2,'GAGAL: model laut tidak lengkap'
hd=b'';vs=b'';mulai=0
for (i,j),ts in sorted(blok.items()):
    X=np.concatenate(ts)
    R=np.zeros(len(X),[('uv','<f4',2),('c','u1',4),('p','<f4',3)])
    R['uv']=X[:,:2];R['c']=np.rint(X[:,2:6]);R['p']=(X[:,6:9]-Cc)*0.05
    hd+=struct.pack('<2f2I',((i+0.5)*400-Cc[0])*0.05,((j+0.5)*400-Cc[1])*0.05,mulai,len(X))
    vs+=R.tobytes();mulai+=len(X)
assert 0<mulai<200000,'GAGAL: jumlah titik %d'%mulai
p=E('~/NFSMW-PSP/main.c');s=open(p).read()
a='static void draw_tiles(float cx';b='langit(tdir, flip); '
assert 'static void laut(' not in s,'GAGAL: sudah pernah dipasang'
assert 'air_px' in s,'GAGAL: patch air belum ada'
assert s.count(a)==1 and s.count(b)==1,'GAGAL: titik sisip tidak pas'
F='''static void laut(float cx, float cy) {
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
'''
s=s.replace(a,F+a).replace(b,b+'laut(cx, cy); ')
out=struct.pack('<2I',len(blok),mulai)+hd+vs
for d in (E('~/tiles/'),V): open(d+'laut.bin','wb').write(out)
open(p,'w').write(s)
print('OK laut segitiga',mulai//3,'KB',len(out)//1024,'di bawah mobil',kena)
