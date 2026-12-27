import struct,os,numpy as np,collections
E=os.path.expanduser;D=E('~/tiles')
L=open(D+'/tiles.txt').read().split('\n');h=L[0].split();SC=float(h[5])
grp=collections.defaultdict(list)
for l in L[1:]:
    e=l.split()
    if len(e)>=5: grp[(int(e[1]),int(e[2]))].append(e[0])
def rd(fn):
    d=open(D+'/'+fn,'rb').read()
    assert d[:4]==b'MWCR' and struct.unpack_from('<I',d,4)[0]==2,fn
    n=struct.unpack_from('<I',d,8)[0];t=struct.unpack_from('<%dI'%(2*n),d,12);p=12+8*n;out=[]
    for k in range(n):
        nv,ni=t[2*k],t[2*k+1]
        V=np.frombuffer(d,'<f4',nv*6,p).reshape(nv,6);p+=nv*24
        I=np.frombuffer(d,'<u2',ni,p).astype(np.int64).reshape(-1,3);p+=ni*2
        out.append((V,I))
    return out
def decim(pos,col,cell):
    q=np.floor(pos/(cell*SC)).astype(np.int64)
    _,inv=np.unique(q,axis=0,return_inverse=True);inv=inv.ravel()
    m=int(inv.max())+1;cnt=np.bincount(inv,minlength=m).astype(np.float64)
    cp=np.stack([np.bincount(inv,weights=pos[:,i].astype(np.float64),minlength=m)/cnt for i in range(3)],1).astype(np.float32)
    ch=[np.rint(np.bincount(inv,weights=((col>>s)&255).astype(np.float64),minlength=m)/cnt).astype(np.uint32) for s in (0,8,16)]
    cc=ch[0]|(ch[1]<<np.uint32(8))|(ch[2]<<np.uint32(16))|np.uint32(0xff000000)
    tr=inv.reshape(-1,3)
    tr=tr[(tr[:,0]!=tr[:,1])&(tr[:,1]!=tr[:,2])&(tr[:,0]!=tr[:,2])]
    _,ix=np.unique(np.sort(tr,axis=1),axis=0,return_index=True)
    return cp,cc,tr[np.sort(ix)]
def write(base,cp,cc,tr):
    parts=[]
    for i in range(0,len(tr),20000):
        ch=tr[i:i+20000];u,inv=np.unique(ch.ravel(),return_inverse=True);inv=inv.ravel()
        Vu=np.zeros((len(u),6),'<u4');Vu[:,2]=cc[u];Vu[:,3:6]=np.ascontiguousarray(cp[u]).view('<u4')
        parts.append((Vu,inv.astype('<u2')))
    res=[]
    for k in range(0,len(parts),32):
        ps=parts[k:k+32];nm=base+('_%d'%(k//32) if k else '')+'.bin'
        w=open(D+'/'+nm,'wb');w.write(b'MWCR'+struct.pack('<2I',2,len(ps)))
        for V,I in ps: w.write(struct.pack('<2I',len(V),len(I)))
        for V,I in ps: w.write(V.tobytes());w.write(I.tobytes())
        w.close();res.append((nm,sum(len(I) for _,I in ps)//3,os.path.getsize(D+'/'+nm)))
    return res
LV=(('a',8),('b',16),('c',32));out=[];tot=collections.Counter();orig=0
for (tx,ty),names in sorted(grp.items()):
    P=[];C=[]
    for nm in names:
        for V,I in rd(nm):
            P.append(V[:,3:6][I].reshape(-1,3));C.append(V.view('<u4')[:,2][I].reshape(-1))
    pos=np.concatenate(P);col=np.concatenate(C);orig+=len(pos)//3
    for lv,cell in LV:
        cp,cc,tr=decim(pos,col,cell)
        if len(tr)==0: continue
        for nm,nt,by in write('%s_%d_%d'%(lv,tx,ty),cp,cc,tr):
            out.append((nm,tx,ty,nt,by));tot[lv+'_tri']+=nt;tot[lv+'_mb']+=by;tot[lv+'_n']+=1
h=open(D+'/lod.txt','w');h.write('LOD a 8 b 16 c 32\n')
for x in out: h.write('%s %d %d %d %d\n'%x)
h.close()
print('asli',orig,'segitiga')
for lv,cell in LV: print('tingkat',lv,'sel',cell,'m: berkas',tot[lv+'_n'],'segitiga',tot[lv+'_tri'],'(%.0f%%)'%(100*tot[lv+'_tri']/orig),'%.1f MB'%(tot[lv+'_mb']/1e6))
