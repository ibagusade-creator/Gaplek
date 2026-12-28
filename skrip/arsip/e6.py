import csv,re,struct,os,sys,shutil,collections
import numpy as np
E=os.path.expanduser
T=500.0;SC=0.05
ISO='/storage/emulated/0/MostWanted/NFSBLACKp.iso'
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='4b91a993'][0]
o=(base[int(r[1])]+int(r[2]))*2048;sz=int(r[3])
f=open(ISO,'rb')
CPS=[];p=0
while p+8<=sz:
    f.seek(o+p);i,l=struct.unpack('<II',f.read(8))
    if l>sz: break
    if i==0x80134000:
        f.seek(o+p+24);nm=re.findall(rb'Scenery_([A-Za-z0-9_]+)',f.read(300))
        if nm and b'Road' in nm[0]: CPS.append((p,l))
    p+=8+l
print('kontainer jalan',len(CPS),flush=True)
def kids(D,s,e):
    while s+8<=e:
        i,l=struct.unpack_from('<II',D,s)
        if i==0: s+=8+l;continue
        if s+8+l>e+8: break
        yield i,s+8,l
        s+=8+l
def load(vb,part):
    mxp=int(part.max());z=len(vb)-len(vb.lstrip(b'\x11'))
    for st in (36,24):
        pp=next((q for q in range(z,-1,-1) if (len(vb)-q)%st==0),None)
        if pp is None: continue
        nv=(len(vb)-pp)//st
        if nv==0 or mxp>=nv: continue
        a=np.frombuffer(vb[pp:pp+nv*st],'<f4').reshape(nv,st//4)
        if np.all(np.abs(a[:,:3])<20000): return st,a
    return None
parts=[];R=[0]*6
for ci,cp in enumerate(CPS):
    if ci%100==0: print('baca',ci,'/',len(CPS),'bagian',len(parts),flush=True)
    f.seek(o+cp[0]+8);D=f.read(cp[1])
    for i,s,l in kids(D,0,len(D)):
        if i!=0x80134010: continue
        for j,s2,l2 in kids(D,s,s+l):
            if j!=0x80134100: continue
            b02=b03=None;b01=[]
            for t,s3,l3 in kids(D,s2,s2+l2):
                if t==0x134b02: b02=D[s3:s3+l3]
                elif t==0x134b03: b03=D[s3:s3+l3]
                elif t==0x134b01: b01.append(D[s3:s3+l3])
            if not(b02 and b03): continue
            pd=len(b02)%96;N=(len(b02)-pd)//96
            cn=[struct.unpack_from('<I',b02,pd+96*n+32)[0]&0xFFFF for n in range(N)]
            tot=sum(cn)
            if 2*tot>len(b03): R[0]+=1;continue
            zz=len(b03)-len(b03.lstrip(b'\x11'));ix=np.frombuffer(b03[zz:zz+2*tot],'<u2').astype(np.int64)
            off=0
            for n in range(min(N,len(b01))):
                c=cn[n];part=ix[off:off+c];off+=c
                if c%3 or c==0: R[1]+=1;continue
                q=load(b01[n],part)
                if q is None: R[2]+=1;continue
                st,a=q
                tri=part.reshape(-1,3);P=a[tri,:3]
                if np.linalg.norm(P-np.roll(P,1,axis=1),axis=2).max()>150: R[5]+=1;continue
                cr=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);ar=np.linalg.norm(cr,axis=1)/2
                e2=np.linalg.norm(P-np.roll(P,1,axis=1),axis=2).max(1)**2
                tri=tri[ar>=0.001*np.maximum(e2,1e-9)]
                if len(tri)==0: continue
                W=np.empty((len(a),8),np.float32)
                W[:,0:2]=a[:,4:6]
                if st==36: W[:,2:5]=a[:,6:9]
                else: W[:,2:5]=(0,0,1)
                W[:,5:8]=a[:,0:3]
                W[:,2]=(np.frombuffer(a[:,3].tobytes(),'<u4')|np.uint32(0xff000000)).astype('<u4').view(np.float32)
                parts.append((W,tri))
    del D
print('bagian',len(parts),'ditolak',R,flush=True)
fp=np.array([W[0,5:8] for W,_ in parts])
mx,my=np.median(fp[:,0]),np.median(fp[:,1])
keep=[k for k in range(len(parts)) if abs(fp[k,0]-mx)<6000 and abs(fp[k,1]-my)<6000]
print('dibuang jauh',len(parts)-len(keep))
parts=[parts[k] for k in keep]
mn=np.min([W[:,5:8].min(0) for W,_ in parts],0);mxx=np.max([W[:,5:8].max(0) for W,_ in parts],0)
Cc=((mn+mxx)/2).astype(np.float32)
print('bbox min',mn.round(0),'maks',mxx.round(0))
tiles=collections.defaultdict(list)
for idx,(W,tri) in enumerate(parts):
    cen=W[tri,5:8].mean(axis=1)
    tt=np.stack([np.floor(cen[:,0]/T),np.floor(cen[:,1]/T)],1).astype(int)
    u,inv=np.unique(tt,axis=0,return_inverse=True);inv=inv.ravel()
    for k in range(len(u)): tiles[(int(u[k][0]),int(u[k][1]))].append((idx,tri[inv==k]))
txm=min(k[0] for k in tiles);tym=min(k[1] for k in tiles)
OUT=E('~/tiles')
shutil.rmtree(OUT,ignore_errors=True);os.makedirs(OUT)
L=[];tot=0
for (tx,ty),lst in sorted(tiles.items()):
    G=[];cv=[];ci_=[];n=0
    for idx,tri in lst:
        W=parts[idx][0]
        u,inv=np.unique(tri,return_inverse=True);inv=inv.ravel()
        if cv and (n+len(u)>60000 or sum(len(x) for x in ci_)+tri.size>60000):
            G.append((np.concatenate(cv),np.concatenate(ci_)));cv=[];ci_=[];n=0
        V=W[u].copy();V[:,5:8]=(V[:,5:8]-Cc)*SC
        cv.append(V);ci_.append((inv+n).astype('<u2'));n+=len(u)
    if cv: G.append((np.concatenate(cv),np.concatenate(ci_)))
    for k in range(0,len(G),32):
        ch=G[k:k+32]
        nm='t_%d_%d%s.bin'%(tx-txm,ty-tym,('_%d'%(k//32)) if k else '')
        w=open(OUT+'/'+nm,'wb');w.write(b'MWCR'+struct.pack('<2I',2,len(ch)))
        for V,I in ch: w.write(struct.pack('<2I',len(V),len(I)))
        for V,I in ch: w.write(V[:,[0,1,2,5,6,7]].astype('<f4').tobytes());w.write(I.astype('<u2').tobytes())
        w.close();b=os.path.getsize(OUT+'/'+nm)
        nt=sum(len(I) for _,I in ch)//3;tot+=b
        L.append((nm,tx-txm,ty-tym,nt,b))
h=open(OUT+'/tiles.txt','w')
h.write('C %f %f %f SC %f T %f txmin %d tymin %d\n'%(Cc[0],Cc[1],Cc[2],SC,T,txm,tym))
for x in L: h.write('%s %d %d %d %d\n'%x)
h.close()
L.sort(key=lambda x:-x[4])
print('tile',len(L),'total MB %.1f'%(tot/1e6),'segitiga',sum(x[3] for x in L))
print('terbesar',[(x[0],x[3],'%.1fMB'%(x[4]/1e6)) for x in L[:5]])
print('grid',max(x[1] for x in L)+1,'x',max(x[2] for x in L)+1)
