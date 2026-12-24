import struct,os,numpy as np,collections
D=os.path.expanduser('~/tiles');L=open(D+'/tiles.txt').read().split('\n');SC=float(L[0].split()[5])
grp=collections.defaultdict(list)
for l in L[1:]:
    e=l.split()
    if len(e)>=5: grp[(int(e[1]),int(e[2]))].append(e[0])
# warna rata-rata tiap tekstur dari texkota.bin
rata={}
with open(os.path.expanduser('~/texkota.bin'),'rb') as f:
    T=f.read()
p=8
for _ in range(struct.unpack_from('<I',T,4)[0]):
    h,w,ht,fm,ln=struct.unpack_from('<I2H2I',T,p);p+=16
    b=8 if fm&255==34 else 16
    c=np.frombuffer(T,'<u2',ln//2,p).reshape(-1,b//2)[:,2:4].astype(np.uint32);p+=ln
    rata[h]=tuple(float(x.mean())/m*255 for x,m in (((c>>11),31),((c>>5)&63,63),(c&31,31)))
def rd(fn):
    d=open(D+'/'+fn,'rb').read();n=struct.unpack_from('<I',d,8)[0];t=struct.unpack_from('<%dI'%(2*n),d,12);p=12+8*n
    akhir=12+8*n+sum(t[2*k]*24+t[2*k+1]*2 for k in range(n))
    ids=struct.unpack_from('<%dI'%n,d,akhir) if len(d)>=akhir+4*n else (0,)*n
    for k in range(n):
        nv,ni=t[2*k],t[2*k+1]
        V=np.frombuffer(d,'<u4',nv*6,p).reshape(nv,6);p+=nv*24
        I=np.frombuffer(d,'<u2',ni,p).astype(np.int64);p+=ni*2
        X=V[I]
        if ids[k] in rata:
            col=X[:,2];baru=np.full(len(X),0xff000000,np.uint32)
            for sh,v in zip((0,8,16),rata[ids[k]]):
                baru|=np.rint(((col>>np.uint32(sh))&255)*(v/255)).astype(np.uint32)<<np.uint32(sh)
            X[:,2]=baru
        yield X
def muat(k):
    A=np.concatenate([x for nm in grp[k] for x in rd(nm)])
    key=np.ascontiguousarray(A[:,3:6]).view('V12').ravel()
    u,ix,inv=np.unique(key,return_index=True,return_inverse=True)
    return u,A[ix,3:6].view('<f4'),A[ix,2],inv.ravel().reshape(-1,3)
# titik yang dipakai >1 tile = perbatasan: dikunci
semua=np.concatenate([muat(k)[0] for k in grp])
u,n=np.unique(semua,return_counts=True);batas=u[n>1];del semua,u,n
print('titik perbatasan',len(batas),flush=True)
def komponen(tr,m):
    lab=np.arange(m)
    while True:
        mn=lab[tr].min(1);baru=lab.copy()
        for i in range(3): np.minimum.at(baru,tr[:,i],mn)
        baru=baru[baru]
        if np.array_equal(baru,lab): return lab
        lab=baru
def write(base,pos,col,tr):
    parts=[]
    for i in range(0,len(tr),20000):
        u,inv=np.unique(tr[i:i+20000].ravel(),return_inverse=True)
        V=np.zeros((len(u),6),'<u4');V[:,2]=col[u];V[:,3:6]=np.ascontiguousarray(pos[u]).view('<u4')
        parts.append((V,inv.ravel().astype('<u2')))
    res=[]
    for k in range(0,len(parts),32):
        ps=parts[k:k+32];nm=base+('_%d'%(k//32) if k else '')+'.bin'
        with open(D+'/'+nm,'wb') as w:
            w.write(b'MWCR'+struct.pack('<2I',2,len(ps)))
            for V,I in ps: w.write(struct.pack('<2I',len(V),len(I)))
            for V,I in ps: w.write(V.tobytes());w.write(I.tobytes())
        res.append((nm,sum(len(I) for _,I in ps)//3,os.path.getsize(D+'/'+nm)))
    return res
out=[];tot=collections.Counter()
for (tx,ty) in sorted(grp):
    key,pos,col,tr=muat((tx,ty));m=len(key);kunci=np.isin(key,batas)
    lab=komponen(tr,m)
    lo=np.full((m,2),np.inf);hi=np.full((m,2),-np.inf)
    np.minimum.at(lo,lab,pos[:,:2]);np.maximum.at(hi,lab,pos[:,:2])
    lebar=(hi-lo).max(1)[lab]/SC
    ada=np.zeros(m,bool);np.logical_or.at(ada,lab,kunci);ada=ada[lab]
    for lv,cell,kecil in (('a',8,6),('b',16,16),('c',32,32)):
        simpan=(lebar>=kecil)|ada
        q=np.c_[np.floor(pos/(cell*SC)).astype(np.int64),np.zeros(m,np.int64)]
        q[kunci,3]=np.flatnonzero(kunci)+1
        _,inv=np.unique(q,axis=0,return_inverse=True);inv=inv.ravel();c=int(inv.max())+1
        cnt=np.bincount(inv,minlength=c)
        cp=np.stack([np.bincount(inv,pos[:,i],c)/cnt for i in range(3)],1).astype('<f4')
        cp[inv[kunci]]=pos[kunci]
        cc=np.full(c,0xff000000,np.uint32)
        for s in (0,8,16):
            cc|=np.rint(np.bincount(inv,(col>>s)&255,c)/cnt).astype(np.uint32)<<np.uint32(s)
        t=inv[tr[simpan[tr[:,0]]]]
        t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
        if not len(t): continue
        _,ix=np.unique(np.sort(t,1),axis=0,return_index=True)
        for nm,nt,by in write('%s_%d_%d'%(lv,tx,ty),cp,cc,t[np.sort(ix)]):
            out.append((nm,tx,ty,nt,by));tot[lv]+=nt
with open(D+'/lod.txt','w') as h:
    h.write('LOD a 8 b 16 c 32\n')
    for x in out: h.write('%s %d %d %d %d\n'%x)
print('segitiga',dict(tot))
