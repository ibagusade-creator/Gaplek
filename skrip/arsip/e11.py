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
def lari(g):
    r=[];a=0
    for i in range(1,len(g)+1):
        if i==len(g) or g[i]!=g[a]: r.append((3*a,3*(i-a),int(g[a])));a=i
    return r
def ekor(R):
    return b'VIS1'+b''.join(struct.pack('<H',len(r))+b''.join(struct.pack('<IIH',*x) for x in r) for r in R)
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
def write(base,pos,col,tr,gg):
    parts=[];RR=[]
    for i in range(0,len(tr),20000):
        u,inv=np.unique(tr[i:i+20000].ravel(),return_inverse=True)
        V=np.zeros((len(u),6),'<u4');V[:,2]=col[u];V[:,3:6]=np.ascontiguousarray(pos[u]).view('<u4')
        parts.append((V,inv.ravel().astype('<u2')));RR.append(lari(gg[i:i+20000]))
    res=[]
    for k in range(0,len(parts),32):
        ps=parts[k:k+32];nm=base+('_%d'%(k//32) if k else '')+'.bin'
        with open(D+'/'+nm,'wb') as w:
            w.write(b'MWCR'+struct.pack('<2I',2,len(ps)))
            for V,I in ps: w.write(struct.pack('<2I',len(V),len(I)))
            for V,I in ps: w.write(V.tobytes());w.write(I.tobytes())
            w.write(bytes(4*len(ps))+ekor(RR[k:k+32]))
        res.append((nm,sum(len(I) for _,I in ps)//3,os.path.getsize(D+'/'+nm)))
    return res
def asli(k):
    A=[];H=[];GG=[]
    for nm in grp[k]:
        d=open(D+'/'+nm,'rb').read();n=struct.unpack_from('<I',d,8)[0];t=struct.unpack_from('<%dI'%(2*n),d,12);p=12+8*n
        akhir=p+sum(t[2*j]*24+t[2*j+1]*2 for j in range(n))
        ids=struct.unpack_from('<%dI'%n,d,akhir) if len(d)>=akhir+4*n else (0,)*n
        q=akhir+4*n;assert d[q:q+4]==b'VIS1','GAGAL: ubin tanpa VIS1 (jalankan e10.py dulu)';q+=4
        for j in range(n):
            nr=struct.unpack_from('<H',d,q)[0];q+=2;g=np.zeros(t[2*j+1]//3,np.int64)
            for _ in range(nr):
                x,y,z=struct.unpack_from('<IIH',d,q);q+=10;g[x//3:(x+y)//3]=z
            GG.append(g)
        for j in range(n):
            nv,ni=t[2*j],t[2*j+1]
            V=np.frombuffer(d,'<u4',nv*6,p).reshape(nv,6);p+=nv*24
            I=np.frombuffer(d,'<u2',ni,p).astype(np.int64);p+=ni*2
            A.append(V[I]);H.append(np.full(ni//3,ids[j] if ids[j] in rata else 0,np.int64))
    A=np.concatenate(A).reshape(-1,3,6);f=A.view('<f4')
    return f[:,:,3:6].astype(np.float64),f[:,:,0:2].astype(np.float64),A[:,:,2],np.concatenate(H),np.concatenate(GG)
def tulis_tex(base,cp,inv,tr,simpan,P,UV,C,H,Gt):
    sel=simpan[tr[:,0]];t=inv[tr[sel]];P,UV,C,H=P[sel],UV[sel],C[sel],H[sel];Gt=Gt[sel]
    ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]);t,P,UV,C,H=t[ok],P[ok],UV[ok],C[ok],H[ok];Gt=Gt[ok]
    if not len(t): return []
    e1=P[:,1]-P[:,0];e2=P[:,2]-P[:,0]
    urut=np.argsort(-np.linalg.norm(np.cross(e1,e2),axis=1),kind='stable')
    _,ix=np.unique(np.sort(t[urut],1),axis=0,return_index=True);ix=np.sort(urut[ix])
    t,P,UV,C,H,e1,e2=t[ix],P[ix],UV[ix],C[ix],H[ix],e1[ix],e2[ix];Gt=Gt[ix]
    Q=cp[t].astype(np.float64);w=Q-P[:,:1]
    d11=(e1*e1).sum(1);d12=(e1*e2).sum(1);d22=(e2*e2).sum(1);det=np.maximum(d11*d22-d12*d12,1e-20)
    w1=(w*e1[:,None]).sum(2);w2=(w*e2[:,None]).sum(2)
    b1=np.clip((d22[:,None]*w1-d12[:,None]*w2)/det[:,None],-2,3)
    b2=np.clip((d11[:,None]*w2-d12[:,None]*w1)/det[:,None],-2,3)
    U=UV[:,:1]+b1[:,:,None]*(UV[:,1:2]-UV[:,:1])+b2[:,:,None]*(UV[:,2:3]-UV[:,:1])
    U-=np.floor(U.min(1,keepdims=True))
    V=np.zeros((len(t),3,6),'<u4')
    V[:,:,0:2]=np.ascontiguousarray(U,'<f4').view('<u4');V[:,:,2]=C
    V[:,:,3:6]=np.ascontiguousarray(Q,'<f4').view('<u4')
    parts=[];RR=[]
    for h in np.unique(H):
        s=np.flatnonzero(H==h);s=s[np.argsort(Gt[s],kind='stable')];G=V[s];gg=Gt[s]
        for i in range(0,len(G),20000):
            X=np.ascontiguousarray(G[i:i+20000].reshape(-1,6))
            _,iv,ii=np.unique(X.view('V24').ravel(),return_index=True,return_inverse=True)
            parts.append((int(h),X[iv],ii.ravel().astype('<u2')));RR.append(lari(gg[i:i+20000]))
    assert len(parts)<=256,'bagian %d'%len(parts)
    nm=base+'.bin'
    with open(D+'/'+nm,'wb') as o:
        o.write(b'MWCR'+struct.pack('<2I',2,len(parts)))
        for _,X,I in parts: o.write(struct.pack('<2I',len(X),len(I)))
        for _,X,I in parts: o.write(X.tobytes());o.write(I.tobytes())
        o.write(struct.pack('<%dI'%len(parts),*[h for h,_,_ in parts]))
        o.write(ekor(RR))
    return [(nm,sum(len(I) for _,_,I in parts)//3,os.path.getsize(D+'/'+nm))]
out=[];tot=collections.Counter()
JALAN=[0xd5a08d5f,0x4921de2e,0xdbd32c25,0x28cd68e6,0xdb34b2a4,0xaa52ce6b,0x961c1aef,0xdbd78f2d,0xc48ab616]
for (tx,ty) in sorted(grp):
    key,pos,col,tr=muat((tx,ty));m=len(key);kunci=np.isin(key,batas)
    lab=komponen(tr,m)
    As=asli((tx,ty))
    jv=np.zeros(m,bool);jv[tr[np.isin(As[3],JALAN)]]=True
    adaj=np.zeros(m,bool);np.logical_or.at(adaj,lab,jv);adaj=adaj[lab]
    lo=np.full((m,2),np.inf);hi=np.full((m,2),-np.inf)
    np.minimum.at(lo,lab,pos[:,:2]);np.maximum.at(hi,lab,pos[:,:2])
    lebar=(hi-lo).max(1)[lab]/SC
    ada=np.zeros(m,bool);np.logical_or.at(ada,lab,kunci);ada=ada[lab]
    for lv,cell,kecil in (('a',8,6),('b',16,16),('c',32,32)):
        kl=kunci|jv if lv!='c' else kunci
        simpan=(lebar>=kecil)|ada|(adaj if lv!='c' else False)
        q=np.c_[np.floor(pos/(cell*SC)).astype(np.int64),np.zeros(m,np.int64)]
        q[kl,3]=np.flatnonzero(kl)+1
        _,inv=np.unique(q,axis=0,return_inverse=True);inv=inv.ravel();c=int(inv.max())+1
        cnt=np.bincount(inv,minlength=c)
        cp=np.stack([np.bincount(inv,pos[:,i],c)/cnt for i in range(3)],1).astype('<f4')
        cp[inv[kl]]=pos[kl]
        cc=np.full(c,0xff000000,np.uint32)
        for s in (0,8,16):
            cc|=np.rint(np.bincount(inv,(col>>s)&255,c)/cnt).astype(np.uint32)<<np.uint32(s)
        if lv=='a':
            for nm,nt,by in tulis_tex('a_%d_%d'%(tx,ty),cp,inv,tr,simpan,*As):
                out.append((nm,tx,ty,nt,by));tot[lv]+=nt
            continue
        sel=simpan[tr[:,0]];t=inv[tr[sel]];g=As[4][sel]
        ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]);t=t[ok];g=g[ok]
        if not len(t): continue
        _,ix=np.unique(np.sort(t,1),axis=0,return_index=True)
        ix=np.sort(ix);ix=ix[np.argsort(g[ix],kind='stable')]
        for nm,nt,by in write('%s_%d_%d'%(lv,tx,ty),cp,cc,t[ix],g[ix]):
            out.append((nm,tx,ty,nt,by));tot[lv]+=nt
with open(D+'/lod.txt','w') as h:
    h.write('LOD a 8 b 16 c 32\n')
    for x in out: h.write('%s %d %d %d %d\n'%x)
print('segitiga',dict(tot))
for v in 'abc':
    z=[x[4] for x in out if x[0][0]==v];print(v,'MB %.1f maks KB %d'%(sum(z)/1e6,max(z or [0])//1024))
