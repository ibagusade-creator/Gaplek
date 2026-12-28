import os,sys
p=os.path.expanduser('~/e11.py');s=open(p).read()
if 'def tulis_tex' in s: sys.exit('BATAL: e11.py sudah dipatch')
fungsi='''def asli(k):
    A=[];H=[]
    for nm in grp[k]:
        d=open(D+'/'+nm,'rb').read();n=struct.unpack_from('<I',d,8)[0];t=struct.unpack_from('<%dI'%(2*n),d,12);p=12+8*n
        akhir=p+sum(t[2*j]*24+t[2*j+1]*2 for j in range(n))
        ids=struct.unpack_from('<%dI'%n,d,akhir) if len(d)>=akhir+4*n else (0,)*n
        for j in range(n):
            nv,ni=t[2*j],t[2*j+1]
            V=np.frombuffer(d,'<u4',nv*6,p).reshape(nv,6);p+=nv*24
            I=np.frombuffer(d,'<u2',ni,p).astype(np.int64);p+=ni*2
            A.append(V[I]);H.append(np.full(ni//3,ids[j] if ids[j] in rata else 0,np.int64))
    A=np.concatenate(A).reshape(-1,3,6);f=A.view('<f4')
    return f[:,:,3:6].astype(np.float64),f[:,:,0:2].astype(np.float64),A[:,:,2],np.concatenate(H)
def tulis_tex(base,cp,inv,tr,simpan,P,UV,C,H):
    sel=simpan[tr[:,0]];t=inv[tr[sel]];P,UV,C,H=P[sel],UV[sel],C[sel],H[sel]
    ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]);t,P,UV,C,H=t[ok],P[ok],UV[ok],C[ok],H[ok]
    if not len(t): return []
    e1=P[:,1]-P[:,0];e2=P[:,2]-P[:,0]
    urut=np.argsort(-np.linalg.norm(np.cross(e1,e2),axis=1),kind='stable')
    _,ix=np.unique(np.sort(t[urut],1),axis=0,return_index=True);ix=np.sort(urut[ix])
    t,P,UV,C,H,e1,e2=t[ix],P[ix],UV[ix],C[ix],H[ix],e1[ix],e2[ix]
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
    parts=[]
    for h in np.unique(H):
        G=V[H==h]
        for i in range(0,len(G),20000):
            X=np.ascontiguousarray(G[i:i+20000].reshape(-1,6))
            _,iv,ii=np.unique(X.view('V24').ravel(),return_index=True,return_inverse=True)
            parts.append((int(h),X[iv],ii.ravel().astype('<u2')))
    assert len(parts)<=256,'bagian %d'%len(parts)
    nm=base+'.bin'
    with open(D+'/'+nm,'wb') as o:
        o.write(b'MWCR'+struct.pack('<2I',2,len(parts)))
        for _,X,I in parts: o.write(struct.pack('<2I',len(X),len(I)))
        for _,X,I in parts: o.write(X.tobytes());o.write(I.tobytes())
        o.write(struct.pack('<%dI'%len(parts),*[h for h,_,_ in parts]))
    return [(nm,sum(len(I) for _,_,I in parts)//3,os.path.getsize(D+'/'+nm))]
out=[];tot=collections.Counter()'''
ganti=[("out=[];tot=collections.Counter()",fungsi),
("        t=inv[tr[simpan[tr[:,0]]]]\n",
"""        if lv=='a':
            for nm,nt,by in tulis_tex('a_%d_%d'%(tx,ty),cp,inv,tr,simpan,*asli((tx,ty))):
                out.append((nm,tx,ty,nt,by));tot[lv]+=nt
            continue
        t=inv[tr[simpan[tr[:,0]]]]
"""),
("print('segitiga',dict(tot))","print('segitiga',dict(tot))\nfor v in 'abc':\n    z=[x[4] for x in out if x[0][0]==v];print(v,'MB %.1f maks KB %d'%(sum(z)/1e6,max(z or [0])//1024))")]
for a,b in ganti:
    if s.count(a)!=1: sys.exit('BATAL, titik sisip %d kali: %r'%(s.count(a),a))
for a,b in ganti: s=s.replace(a,b)
compile(s,p,'exec')
os.rename(p,p[:-3]+'_polos.py');open(p,'w').write(s);print('e11.py dipatch')
