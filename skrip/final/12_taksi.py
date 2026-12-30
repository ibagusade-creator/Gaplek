# pakai: python3 12_taksi.py folder_hasil -> taksi.bin, takstex.bin, taksi.png (perlu mw_list.txt, mw_idx.csv di HOME)
# posisi roda dihitung dari ukuran badan (perkiraan sendiri, bukan dari ISO)
import os,re,io,csv,sys,ast,struct
import numpy as np
from PIL import Image,ImageDraw
D=os.path.dirname(os.path.abspath(__file__)); OUT=sys.argv[1]; h=os.path.expanduser('~/')
def ambil(path,nama):
    t=ast.parse(open(path).read()); ns={'struct':struct}
    exec(compile(ast.Module([n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in nama],[]),path,'exec'),ns)
    return [ns[n] for n in nama]
jdlz,cari=ambil(D+'/../arsip/jd.py',['jdlz','find'])
huff,=ambil(D+'/03_vinyl.py',['huff'])
base={}
for l in open(h+'mw_list.txt'):
    m=re.match(r'(\d+) (\d+) NFS/ZZDATA(\d+)\.BIN',l)
    if m: base[int(m[3])]=int(m[2])*2048
idx={r[0]:r for r in csv.reader(open(h+'mw_idx.csv'))}
iso=open(os.environ.get('ISO','/storage/emulated/0/MostWanted/NFSBLACKp.iso'),'rb')
def rekaman(k):
    r=idx[k]; iso.seek(base[int(r[1])]+int(r[2])*2048); return iso.read(int(r[3]))
# tekstur
P_=rekaman('8d6ecace')
s,l=cari(P_,0,len(P_),0x33310003); H_=P_[s:s+l]
s,l=cari(P_,0,len(P_),0x33320002); B=P_[s:s+l]; B=B[len(B)-len(B.lstrip(b'\x11')):]
recs=[struct.unpack_from('<6I',H_,24*i) for i in range(len(H_)//24)]
b0=min(x[1] for x in recs)
texid={}; texdat=[]
for hh,off,sz,dz,a,b in recs:
    blk=B[off-b0:off-b0+sz]
    t=jdlz(blk) if blk[:4]==b'JDLZ' else huff(blk) if blk[:4]==b'HUFF' else None
    if t is None: print('TEX %08x dilewati'%hh, blk[:4]); continue
    hd=t[-184:]; px=t[:-184]; W,Ht=struct.unpack('<HH',hd[68:72]); f=hd[74]
    print('TEX %08x %dx%d format %d'%(hh,W,Ht,f))
    if f not in (0x22,0x24): continue
    dds=b'DDS '+struct.pack('<7I',124,0x81007,Ht,W,len(px),0,1)+bytes(44)+struct.pack('<2I4s5I',32,4,b'DXT1' if f==0x22 else b'DXT3',0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)+px
    im=Image.open(io.BytesIO(dds)).convert('RGBA')
    texid['%08x'%hh]=len(texdat); texdat.append(im)
# ban traffic: TRAFFIC_TIRE dari rekaman 4c937012
_R=rekaman('4c937012')
_s,_l=cari(_R,0,len(_R),0x33310004); _I=_R[_s:_s+_l]
_e=[_I[i:i+124] for i in range(0,len(_I),124) if _I[i+36:i+40]==struct.pack('<I',0x896efc91)]
assert len(_e)==1 and _e[0][74]==0x22 and struct.unpack_from('<HH',_e[0],68)==(128,128),'GAGAL: TRAFFIC_TIRE'
_s,_l=cari(_R,0,len(_R),0x33320002); _B=_R[_s:_s+_l]; _B=_B[len(_B)-len(_B.lstrip(b'\x11')):]
_o=struct.unpack_from('<I',_e[0],48)[0]; _x=_B[_o:_o+8192]
_dds=b'DDS '+struct.pack('<7I',124,0x81007,128,128,len(_x),0,1)+bytes(44)+struct.pack('<2I4s5I',32,4,b'DXT1',0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)+_x
texid['896efc91']=len(texdat); texdat.append(Image.open(io.BytesIO(_dds)).convert('RGBA'))
# geometri
d=rekaman('b1e3aa56')
def kids(o,e):
    while o+8<=e:
        i,z=struct.unpack_from('<II',d,o); yield i,o+8,z; o+=8+z
def mesh(b,z):
    c=[k for k in kids(b,b+z) if k[0]==0x80134100]
    if not c: return []
    ks=list(kids(c[0][1],c[0][1]+c[0][2]))
    b02=[k for k in ks if k[0]==0x134b02]; b03=[k for k in ks if k[0]==0x134b03]; b01=[k for k in ks if k[0]==0x134b01]
    n=(b02[0][2]-4)//96; assert n==len(b01),'GAGAL: jumlah bagian'
    ix=d[b03[0][1]:b03[0][1]+b03[0][2]]; pos=0
    while pos<len(ix) and ix[pos]==0x11: pos+=1
    out=[]
    for k in range(n):
        cnt=struct.unpack_from('<I',d,b02[0][1]+4+96*k+32)[0]&0xffff
        raw=d[b01[k][1]:b01[k][1]+b01[k][2]]; q=0
        while q<len(raw) and raw[q]==0x11: q+=1
        nv=-(-(len(raw)-q)//32); q=len(raw)-32*nv
        V=[struct.unpack_from('<8f',raw,q+32*j) for j in range(nv)]
        ids=struct.unpack_from('<%dH'%cnt,ix,pos); pos+=cnt*2
        d9=struct.unpack_from('<I',d,b02[0][1]+4+96*k+36)[0]&255
        if cnt and max(ids)<nv: out.append((V,ids,d9))
    return out
top=next(kids(0,len(d)))
badan=[]; ban=[]
for i,b,z in kids(8,8+top[2]):
    if i!=0x80134010: continue
    nm=''; T=[]
    for ci,cb,cz in kids(b,b+z):
        if ci==0x134011:
            m=re.search(rb'TRAFTAXI_[A-Z0-9_]+',d[cb:cb+cz]); nm=m.group().decode() if m else ''
        if ci==0x134012: T=['%08x'%struct.unpack_from('<I',d,cb+k)[0] for k in range(0,cz-3,8)]
    if not nm.endswith('_C') or 'DRIVER' in nm: continue
    for V,ids,d9 in mesh(b,z):
        th=T[d9] if d9<len(T) else ''; th='896efc91' if th in ('57ce4c4d','ba87ad15','5499e091','5d0cdef7','1db99e8f','2dd81d07') else th
        (ban if 'TIRE' in nm else badan).append((nm,V,ids,th))
assert badan and ban,'GAGAL: badan/ban kosong'
lo=np.min([v[:3] for _,V,_,_ in badan for v in V],0); hi=np.max([v[:3] for _,V,_,_ in badan for v in V],0)
tl=np.min([v[:3] for _,V,_,_ in ban for v in V],0); th_=np.max([v[:3] for _,V,_,_ in ban for v in V],0)
FX,RX,HY,WZ=hi[0]-0.72,lo[0]+0.95,hi[1]-0.36,lo[2]+0.1
print('badan',lo.round(2),hi.round(2)); print('ban',tl.round(2),th_.round(2))
print('roda FX %.2f RX %.2f HY %.2f WZ %.2f'%(FX,RX,HY,WZ))
G={}
def tambah(nm,V,ids,th,T):
    k=texid.get(th,-99)
    if k==-99: k=-2 if 'TIRE' in nm else -3 if ('WINDOW' in nm or 'BASE' in nm) else -4
    a,b=G.setdefault(k,([],[])); n=len(a); a.extend(T(s) for s in V); b.extend(i+n for i in ids)
for nm,V,ids,th in badan: tambah(nm,V,ids,th,lambda s:(s[3],s[4],s[5],s[6],s[7],s[0],s[1],s[2]))
for nm,V,ids,th in ban:
    for x in (FX,RX):
        tambah(nm,V,ids,th,lambda s,x=x:(s[3],s[4],s[5],-s[6],s[7],s[0]+x,HY+0.23-s[1],s[2]+WZ))
        tambah(nm,V,ids,th,lambda s,x=x:(s[3],s[4],s[5],s[6],s[7],s[0]+x,s[1]-HY-0.23,s[2]+WZ))
ks=sorted(G)
os.makedirs(OUT,exist_ok=True)
o=b'MWCR'+struct.pack('<II',1,len(ks))+b''.join(struct.pack('<II',len(G[k][0]),len(G[k][1])) for k in ks)
for k in ks:
    assert len(G[k][0])<65536
    o+=b''.join(struct.pack('<8f',*v) for v in G[k][0])+struct.pack('<%dH'%len(G[k][1]),*G[k][1])
o+=b''.join(struct.pack('<i',k) for k in ks)
open(OUT+'/taksi.bin','wb').write(o)
open(OUT+'/takstex.bin','wb').write(b'MWTX'+struct.pack('<I',len(texdat))+b''.join(struct.pack('<II',*im.size)+im.tobytes() for im in texdat))
for k in ks: print('bagian tex',k,'vertex',len(G[k][0]),'segitiga',len(G[k][1])//3)
# pratinjau: samping, depan serong, atas
warna={-2:(30,30,30),-3:(60,80,100),-4:(120,120,120)}
def gambar(yaw,pitch,W=480,Hh=260):
    c,s=np.cos(yaw),np.sin(yaw); cp,sp=np.cos(pitch),np.sin(pitch)
    img=np.zeros((Hh,W,3),np.uint8)+200; zb=np.full((Hh,W),-1e9)
    pusat=(lo+hi)/2; sk=(W-40)/np.linalg.norm((hi-lo)[:2])
    for k in ks:
        V=np.array(G[k][0]); I=np.array(G[k][1]).reshape(-1,3)
        p=V[:,5:8]-pusat
        x=p[:,0]*c-p[:,1]*s; dp=p[:,0]*s+p[:,1]*c
        sx=W/2+x*sk; sy=Hh/2-(p[:,2]*cp-dp*sp)*sk; sz=-(dp*cp+p[:,2]*sp)*-1
        sz=-dp*cp+p[:,2]*sp
        tx=np.asarray(texdat[k].convert('RGB')) if k>=0 else None
        for t in I:
            X,Y,Z=sx[t],sy[t],sz[t]
            det=(Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2])
            if abs(det)<1e-6: continue
            x0,x1=max(int(X.min()),0),min(int(X.max())+1,W-1); y0,y1=max(int(Y.min()),0),min(int(Y.max())+1,Hh-1)
            if x1<x0 or y1<y0: continue
            gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
            a=((Y[1]-Y[2])*(gx-X[2])+(X[2]-X[1])*(gy-Y[2]))/det
            b=((Y[2]-Y[0])*(gx-X[2])+(X[0]-X[2])*(gy-Y[2]))/det
            g=1-a-b
            z=a*Z[0]+b*Z[1]+g*Z[2]
            m=(a>=-1e-4)&(b>=-1e-4)&(g>=-1e-4)&(z>zb[gy,gx])
            if not m.any(): continue
            zb[gy[m],gx[m]]=z[m]
            if tx is None: img[gy[m],gx[m]]=warna.get(k,(150,150,150))
            else:
                uv=V[t,0:2]; u=a*uv[0,0]+b*uv[1,0]+g*uv[2,0]; v=a*uv[0,1]+b*uv[1,1]+g*uv[2,1]
                th2,tw=tx.shape[:2]
                img[gy[m],gx[m]]=tx[(np.floor(v[m]*th2).astype(int))%th2,(np.floor(u[m]*tw).astype(int))%tw]
    return Image.fromarray(img)
lembar=Image.new('RGB',(480,780),(255,255,255))
for n,(yw,pt) in enumerate(((0.0,0.0),(np.radians(125),np.radians(18)),(0.0,np.radians(89)))):
    lembar.paste(gambar(yw,pt),(0,260*n))
lembar.save(OUT+'/taksi.png')
print('OK',OUT+'/taksi.png',len(o),'byte')
