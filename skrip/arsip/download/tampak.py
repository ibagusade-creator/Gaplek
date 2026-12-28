# pasang daftar tampak asli (vis.bin) ke e10.py, e11.py, main.c
import subprocess,shutil
H='/data/data/com.termux/files/home/';R=H+'NFSMW-PSP'
e=open(H+'e10.py').read();f=open(H+'e11.py').read()
h=subprocess.check_output(['git','-C',R,'log','-1','--format=%h','--grep=bukit tol disembunyikan']).decode().strip()
assert h,'GAGAL: commit tol tidak ketemu'
s=subprocess.check_output(['git','-C',R,'show',h+':main.c']).decode()
assert 'jalan_w' not in e,'GAGAL: e10.py masih versi tinggi.py'
assert 'VIS1' not in e+f+s,'GAGAL: sudah pernah dipasang'
def ganti(t,a,b):
    assert t.count(a)==1,'GAGAL: titik sisip tidak pas: '+a.strip()[:60]
    return t.replace(a,b)

EKOR='''def lari(g):
    r=[];a=0
    for i in range(1,len(g)+1):
        if i==len(g) or g[i]!=g[a]: r.append((3*a,3*(i-a),int(g[a])));a=i
    return r
def ekor(R):
    return b'VIS1'+b''.join(struct.pack('<H',len(r))+b''.join(struct.pack('<IIH',*x) for x in r) for r in R)
'''
# ---- e10.py
TAMPAK='''def tulis_tampak(OUT,gid,Cc,vis='/storage/emulated/0/Gapleknfs/vis.bin'):
    d=open(vis,'rb').read();p=0;C={}
    while p+8<=len(d):
        i,n=struct.unpack_from('<II',d,p);C[i]=d[p+8:p+8+n];p+=8+n
    v=C[0x34153];D={}
    for m in re.finditer(rb'\\x0b\\0\\0\\0\\x0b\\0\\0\\0\\0\\0\\0\\0',v):
        no,a=struct.unpack_from('<HB',v,m.start()+12);D[no]=set(struct.unpack_from('<%dH'%a,v,m.start()+18))
    c=C[0x34152];p=0;B=[]
    while p<len(c):
        while struct.unpack_from('<I',c,p)[0]==11: p+=4
        no,n=struct.unpack_from('<HB',c,p);q=np.array(struct.unpack_from('<%df'%(2*n),c,p+28),np.float32).reshape(n,2);p+=28+8*n
        if no in D: B.append((no,(q-Cc[:2])*SC))
    w=(len(gid)+31)//32;S=sorted(gid,key=gid.get)
    with open(OUT+'/tampak.bin','wb') as o:
        o.write(b'MWVS'+struct.pack('<3I',len(B),len(gid),w))
        for no,q in B:
            bit=np.zeros(w,np.uint32)
            for k,x in enumerate(S):
                if not x or x&D[no] or no in x: bit[k//32]|=np.uint32(1<<(k%32))
            o.write(struct.pack('<I',len(q))+q.astype('<f4').tobytes()+bit.astype('<u4').tobytes())
    print('tampak wilayah',len(B),'kelompok',len(gid))
'''
e=ganti(e,'def buat(A,sec,models,OUT,ada):\n',EKOR+TAMPAK+'def buat(A,sec,models,OUT,ada):\n    kunci_w={};asal={};seksi=collections.defaultdict(set);sk={};KC={}\n')
e=ganti(e,'    def pasang(W,tri,h):\n','    def pasang(W,tri,h,g=None):\n')
e=ganti(e,'        parts.append((W,tri,h))\n','        parts.append((W,tri,h))\n        if g is not None: kunci_w[id(W)]=g\n')
# potongan tol kembali ke ubin biasa
e=ganti(e,"            if mn.startswith('TRN_CT_PROPS_HIGHWAY1') and ps and min(float(W[:,5].min()) for W,_,_ in ps)>100: tol.update(id(W) for W,_,_ in ps)\n",'')
e=ganti(e,'                pasang(W,tri,h)\n',"                pasang(W,tri,h,('o',s2-8))\n")
e=ganti(e,"        h=int(x['hash'],16);M[h]=","        h=int(x['hash'],16);asal[int(x['objek'])]=h;M[h]=")
a='        O=d[1][len(d[1])%72:];I=d[2][len(d[2])%64:]\n'
e=ganti(e,a,a+"        no=struct.unpack_from('<I',d[0],12)[0]\n")
a="            hs=struct.unpack_from('<3I',O,72*k+28)\n"
e=ganti(e,a,a+'            seksi[hs[0]].add(no)\n')
a="            if key in seen or (kat=='XO' and dim<6): continue\n"
e=ganti(e,a,'            sk.setdefault(key,set()).add(no)\n'+a)
e=ganti(e,'            PN[len(cand)]=','            KC[len(cand)]=key\n            PN[len(cand)]=')
e=ganti(e,'V[:,3:6]=W[:,3:6]@m+pv;pasang(V,tri,th)\n',"V[:,3:6]=W[:,3:6]@m+pv;pasang(V,tri,th,('k',KC[___]))\n")
a='    tiles=collections.defaultdict(lambda:collections.defaultdict(list))\n'
e=ganti(e,a,'''    gid={frozenset():0};GW={};ro=[0,0]
    for W,_,_ in parts:
        t,v=kunci_w[id(W)]
        x=frozenset(seksi.get(asal.get(v),())) if t=='o' else frozenset(sk[v])
        if t=='o': ro[0]+=1;ro[1]+=bool(x)
        GW[id(W)]=gid.setdefault(x,len(gid))
    print('jalan bersesi',ro[1],'dari',ro[0],flush=True)
    assert ro[1]>=0.9*ro[0],'GAGAL: seksi jalan tidak cocok'
'''+a)
e=ganti(e,'        G=[]\n        for h,lst in g.items():\n','        G=[];RR=[]\n        for h,lst in g.items():\n')
e=ganti(e,'            cv=[];ci=[];n=0;ni=0\n','            cv=[];ci=[];cr=[];n=0;ni=0\n')
e=ganti(e,'            for W,tri in lst:\n                u,inv','            for W,tri in sorted(lst,key=lambda x:GW[id(x[0])]):\n                u,inv')
e=ganti(e,'np.concatenate(ci)));cv=[];ci=[];n=0;ni=0\n','np.concatenate(ci)));RR.append(lari(cr));cv=[];ci=[];cr=[];n=0;ni=0\n')
e=ganti(e,'n+=len(u);ni+=tri.size\n','n+=len(u);ni+=tri.size;cr+=[GW[id(W)]]*(tri.size//3)\n')
e=ganti(e,'            G.append((h,np.concatenate(cv),np.concatenate(ci)))\n','            G.append((h,np.concatenate(cv),np.concatenate(ci)));RR.append(lari(cr))\n')
e=ganti(e,'        G=G[:256];','        G=G[:256];RR=RR[:256];')
a="            w.write(struct.pack('<%dI'%len(G),*[h for h,_,_ in G]))\n"
e=ganti(e,a,a+'            w.write(ekor(RR))\n')
e=ganti(e,"    print('tile',len(L),","    tulis_tampak(OUT,gid,Cc)\n    print('tile',len(L),")

# ---- e11.py
f=ganti(f,'def rd(fn):\n',EKOR+'def rd(fn):\n')
f=ganti(f,'def write(base,pos,col,tr):\n    parts=[]\n','def write(base,pos,col,tr,gg):\n    parts=[];RR=[]\n')
f=ganti(f,"        parts.append((V,inv.ravel().astype('<u2')))\n","        parts.append((V,inv.ravel().astype('<u2')));RR.append(lari(gg[i:i+20000]))\n")
f=ganti(f,'            for V,I in ps: w.write(V.tobytes());w.write(I.tobytes())\n',"            for V,I in ps: w.write(V.tobytes());w.write(I.tobytes())\n            w.write(bytes(4*len(ps))+ekor(RR[k:k+32]))\n")
f=ganti(f,'    A=[];H=[]\n','    A=[];H=[];GG=[]\n')
a='        for j in range(n):\n            nv,ni=t[2*j],t[2*j+1]\n'
f=ganti(f,a,'''        q=akhir+4*n;assert d[q:q+4]==b'VIS1','GAGAL: ubin tanpa VIS1 (jalankan e10.py dulu)';q+=4
        for j in range(n):
            nr=struct.unpack_from('<H',d,q)[0];q+=2;g=np.zeros(t[2*j+1]//3,np.int64)
            for _ in range(nr):
                x,y,z=struct.unpack_from('<IIH',d,q);q+=10;g[x//3:(x+y)//3]=z
            GG.append(g)
'''+a)
f=ganti(f,'A[:,:,2],np.concatenate(H)\n','A[:,:,2],np.concatenate(H),np.concatenate(GG)\n')
f=ganti(f,'def tulis_tex(base,cp,inv,tr,simpan,P,UV,C,H):\n','def tulis_tex(base,cp,inv,tr,simpan,P,UV,C,H,Gt):\n')
f=ganti(f,'P,UV,C,H=P[sel],UV[sel],C[sel],H[sel]\n','P,UV,C,H=P[sel],UV[sel],C[sel],H[sel];Gt=Gt[sel]\n')
f=ganti(f,'t,P,UV,C,H=t[ok],P[ok],UV[ok],C[ok],H[ok]\n','t,P,UV,C,H=t[ok],P[ok],UV[ok],C[ok],H[ok];Gt=Gt[ok]\n')
f=ganti(f,'H[ix],e1[ix],e2[ix]\n','H[ix],e1[ix],e2[ix];Gt=Gt[ix]\n')
f=ganti(f,'    parts=[]\n    for h in np.unique(H):\n        G=V[H==h]\n','    parts=[];RR=[]\n    for h in np.unique(H):\n        s=np.flatnonzero(H==h);s=s[np.argsort(Gt[s],kind=\'stable\')];G=V[s];gg=Gt[s]\n')
f=ganti(f,"            parts.append((int(h),X[iv],ii.ravel().astype('<u2')))\n","            parts.append((int(h),X[iv],ii.ravel().astype('<u2')));RR.append(lari(gg[i:i+20000]))\n")
a="        o.write(struct.pack('<%dI'%len(parts),*[h for h,_,_ in parts]))\n"
f=ganti(f,a,a+'        o.write(ekor(RR))\n')
f=ganti(f,'    lab=komponen(tr,m)\n','    lab=komponen(tr,m)\n    As=asli((tx,ty))\n')
f=ganti(f,"simpan,*asli((tx,ty))):","simpan,*As):")
a='''        t=inv[tr[simpan[tr[:,0]]]]
        t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
'''
f=ganti(f,a,'''        sel=simpan[tr[:,0]];t=inv[tr[sel]];g=As[4][sel]
        ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]);t=t[ok];g=g[ok]
''')
f=ganti(f,'cp,cc,t[np.sort(ix)]):\n','cp,cc,t[ix],g[ix]):\n')
f=ganti(f,"        for nm,nt,by in write(","        ix=np.sort(ix);ix=ix[np.argsort(g[ix],kind='stable')]\n        for nm,nt,by in write(")

# ---- main.c
s=ganti(s,'typedef struct { unsigned int nv, ni; TVtx *v; unsigned short *i; } TPart;\n',
 'typedef struct { unsigned int a, n, g; } Lari;\ntypedef struct { unsigned int nv, ni; TVtx *v; unsigned short *i; unsigned int nl; Lari *l; } TPart;\n')
s=ganti(s,'free(s->p[k].v); free(s->p[k].i); ','free(s->p[k].v); free(s->p[k].i); free(s->p[k].l); s->p[k].l = NULL; s->p[k].nl = 0; ')
s=ganti(s,'s->p[k].v = NULL; s->p[k].i = NULL; }\n    s->np = n;','s->p[k].v = NULL; s->p[k].i = NULL; s->p[k].l = NULL; s->p[k].nl = 0; }\n    s->np = n;')
a='    if (fread(s->tid, 4, n, f) != n) memset(s->tid, 0, sizeof s->tid);\n'
s=ganti(s,a,'''    if (fread(s->tid, 4, n, f) != n) memset(s->tid, 0, sizeof s->tid);
    else if (fread(m, 1, 4, f) == 4 && !memcmp(m, "VIS1", 4)) for (unsigned int k = 0; k < n; k++) {
        unsigned short nl = 0, g;
        if (fread(&nl, 2, 1, f) != 1 || !nl) continue;
        Lari *l = (Lari *)malloc(nl * sizeof(Lari));
        if (!l) break;
        unsigned int j;
        for (j = 0; j < nl; j++) {
            if (fread(&l[j].a, 4, 2, f) != 2 || fread(&g, 2, 1, f) != 1) break;
            l[j].g = g;
        }
        s->p[k].l = l; s->p[k].nl = j;
    }
''')
a='static void draw_tiles(float cx, float cy, float ang) {\n'
s=ganti(s,a,'''/* daftar tampak asli game: wilayah mobil menentukan kelompok seksi yang digambar */
static const unsigned int *tampak_bit = NULL; static unsigned int tampak_n = 0;
static int di_dalam(const float *q, unsigned int n, float x, float y) {
    int r = 0;
    for (unsigned int i = 0, j = n - 1; i < n; j = i++)
        if ((q[2 * i + 1] > y) != (q[2 * j + 1] > y) && x < (q[2 * j] - q[2 * i]) * (y - q[2 * i + 1]) / (q[2 * j + 1] - q[2 * i + 1]) + q[2 * i]) r = !r;
    return r;
}
static void pilih_tampak(float cx, float cy) {
    static int siap = 0, kini = -1; static unsigned int ns, ng, nw, *bit, *npt; static float **pt;
    if (!siap) {
        siap = -1;
        char q[300]; snprintf(q, sizeof q, "%stampak.bin", tdir);
        FILE *f = fopen(q, "rb");
        if (!f) return;
        char m[4];
        if (fread(m, 1, 4, f) == 4 && !memcmp(m, "MWVS", 4) && fread(&ns, 4, 1, f) == 1 && fread(&ng, 4, 1, f) == 1 && fread(&nw, 4, 1, f) == 1 && ns < 2000 && nw < 2048) {
            bit = (unsigned int *)malloc(ns * nw * 4); npt = (unsigned int *)malloc(ns * 4); pt = (float **)malloc(ns * sizeof(float *));
            unsigned int i = 0;
            if (bit && npt && pt) for (; i < ns; i++) {
                if (fread(&npt[i], 4, 1, f) != 1 || npt[i] > 256) break;
                pt[i] = (float *)malloc(npt[i] * 8);
                if (!pt[i] || fread(pt[i], 8, npt[i], f) != npt[i] || fread(bit + i * nw, 4, nw, f) != nw) break;
            }
            if (ns && i == ns) siap = 1;
        }
        fclose(f);
    }
    if (siap != 1) return;
    if (kini < 0 || !di_dalam(pt[kini], npt[kini], cx, cy))
        for (unsigned int i = 0; i < ns; i++) if (di_dalam(pt[i], npt[i], cx, cy)) { kini = i; break; }
    if (kini >= 0) { tampak_bit = bit + kini * nw; tampak_n = ng; }
}
static void gambar_bagian(const TPart *p) {
    unsigned int a = 0, n = 0;
    if (!p->l || !tampak_bit) n = p->ni;
    else for (unsigned int j = 0; j < p->nl; j++) {
        const Lari *l = &p->l[j];
        if ((l->g < tampak_n && !(tampak_bit[l->g >> 5] & (1u << (l->g & 31)))) || l->a + l->n > p->ni) continue;
        if (n && a + n == l->a) n += l->n;
        else {
            if (n) sceGumDrawArray(GU_TRIANGLES, GU_TEXTURE_32BITF | GU_COLOR_8888 | GU_VERTEX_32BITF | GU_INDEX_16BIT | GU_TRANSFORM_3D, n, p->i + a, p->v);
            a = l->a; n = l->n;
        }
    }
    if (n) sceGumDrawArray(GU_TRIANGLES, GU_TEXTURE_32BITF | GU_COLOR_8888 | GU_VERTEX_32BITF | GU_INDEX_16BIT | GU_TRANSFORM_3D, n, p->i + a, p->v);
}
'''+a+'    pilih_tampak(cx, cy);\n')
s=ganti(s,'            }\n            sceGumDrawArray(GU_TRIANGLES, GU_TEXTURE_32BITF | GU_COLOR_8888 | GU_VERTEX_32BITF | GU_INDEX_16BIT | GU_TRANSFORM_3D, p->ni, p->i, p->v);\n','            }\n            gambar_bagian(p);\n')

# semua titik sisip pas, baru tulis
shutil.copy(H+'e10.py',H+'e10_sebelum_tampak.py');shutil.copy(H+'e11.py',H+'e11_sebelum_tampak.py')
compile(e,'e10','exec');compile(f,'e11','exec')
open(H+'e10.py','w').write(e);open(H+'e11.py','w').write(f);open(R+'/main.c','w').write(s)
print('OK tampak')
