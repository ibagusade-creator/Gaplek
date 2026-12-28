import struct,os,shutil,subprocess
import numpy as np
H='/data/data/com.termux/files/home/'
ISO=__import__('os').environ.get('ISO','/storage/emulated/0/MostWanted/NFSBLACKp.iso')
V='/storage/emulated/0/IDM/PSP/GAME/MWVIEW/tiles/'
MAIN=H+'NFSMW-PSP/main.c'

def blok_carp(path):
    f=open(path,'rb');pat=struct.pack('<I',0x3b801);buf=f.read(1<<24)
    while buf:
        lagi=f.read(1<<24);d=buf+lagi[:1<<21];i=d.find(pat)
        while 0<=i<len(buf):
            if i%4==0 and i+8<=len(d):
                s=struct.unpack_from('<I',d,i+4)[0]
                if s<(1<<21) and i+8+s<=len(d) and b'PRAC' in d[i+8:i+72]:
                    yield d[i+8:i+8+s]
            i=d.find(pat,i+1)
        buf=lagi

def dinding(blok,Cc):
    out=[]
    for x in blok:
        C=x[x.find(b'PRAC'):];q=0x30;ent=[]
        while True:
            k,_,n,o=struct.unpack_from('<4I',C,q)
            if k>>24!=0x63: break
            ent.append((k,n,o));q+=16
        art={};inst=[]
        for i,(k,n,o) in enumerate(ent):
            s=o+0x30+0x10*i
            if k>>16==0x6361:
                _,ssz,cnt,sz=struct.unpack_from('<4H',C,s)
                assert sz==cnt*32,'format artikel tidak dikenal'
                art[k&0xffff]=np.frombuffer(C,'<f4',cnt*8,s+16+ssz).reshape(cnt,2,4)
            elif k>>16==0x6369:
                inst+=[s+64*j for j in range(n)]
        for r in inst:
            idx=struct.unpack_from('<H',C,r+26)[0]
            if idx not in art or not len(art[idx]) or struct.unpack_from('<H',C,r+24)[0]: continue
            kanan=np.frombuffer(C,'<f4',3,r).astype(float)
            depan=np.frombuffer(C,'<f4',3,r+32).astype(float)
            pos=np.frombuffer(C,'<f4',3,r+48).astype(float)
            M=np.array([kanan,np.cross(depan,kanan),depan])
            S=(art[idx][:,:,:3]-pos)@np.linalg.inv(M)
            G=np.stack([S[:,:,2],-S[:,:,0],S[:,:,1]],2)-Cc
            out.append(np.c_[G[:,0,:2],G[:,1,:2],G[:,:,2].min(1),G[:,:,2].max(1)])
    a=np.concatenate(out)
    a=np.unique(np.round(a*4).astype(np.int64),axis=0)
    assert np.abs(a).max()<32000,'koordinat di luar batas'
    return a.astype('<i2')

def berkas(a,path,sel=200):
    lo=np.minimum(a[:,0:2],a[:,2:4]).astype(int);hi=np.maximum(a[:,0:2],a[:,2:4]).astype(int)
    x0,y0=lo.min(0);nx,ny=((hi.max(0)-(x0,y0))//sel+1)
    G=[[] for _ in range(int(nx*ny))]
    for i,(p,q) in enumerate(zip((lo-(x0,y0))//sel,(hi-(x0,y0))//sel)):
        for cy in range(p[1],q[1]+1):
            for cx in range(p[0],q[0]+1): G[cy*nx+cx].append(i)
    awal=np.cumsum([0]+[len(g) for g in G]).astype('<u4')
    idx=np.array([i for g in G for i in g],int)
    with open(path,'wb') as w:
        w.write(b'MWDD'+struct.pack('<5i',int(x0),int(y0),int(nx),int(ny),len(idx))+awal.tobytes()+a[idx].tobytes())
    return len(idx)

KODE=r'''#include <stdlib.h>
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
'''

if __name__=='__main__':
    s=open(MAIN).read()
    A='static int tabrak(float x, float y, float z, float dx, float dy, float lx, float ly) {'
    B='if (kena_barrier(x, y, z, dx, dy, lx, ly)) return 1;'
    assert s.count(A)==1 and s.count(B)==1 and 'kena_dinding' not in s,'GAGAL: titik sisip tidak pas / sudah dipatch'
    Cc=np.array(open(H+'tiles/tiles.txt').readline().split()[1:4],float)
    print('membaca ISO...',flush=True)
    a=dinding(blok_carp(ISO),Cc)
    assert len(a)>10000,'GAGAL: dinding cuma %d'%len(a)
    n=berkas(a,H+'tiles/dinding.bin')
    shutil.copy(H+'tiles/dinding.bin',V+'dinding.bin')
    s=s.replace(A,KODE+A).replace(B,B+'\n    if (kena_dinding(x, y, z, dx, dy, lx, ly)) return 1;')
    open(MAIN,'w').write(s)
    print('OK dinding',len(a),'rujukan',n,'KB',os.path.getsize(V+'dinding.bin')//1024)
    for c in (['git','add','main.c'],['git','commit','-m','dinding asli dari CARP'],['git','push']):
        subprocess.run(c,cwd=H+'NFSMW-PSP',check=True)
