import csv,re,struct,os,sys,shutil
E=os.path.expanduser
K=int(sys.argv[1]) if len(sys.argv)>1 else 0
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='4b91a993'][0]
o=(base[int(r[1])]+int(r[2]))*2048;sz=int(r[3])
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
def hd(p):
    f.seek(o+p);return struct.unpack('<II',f.read(8))
p=0;k=0;cp=None
CPS=[]
while p+8<=sz:
    i,l=hd(p)
    if l>sz: break
    if i==0x80134000:
        f.seek(o+p+24);nm=re.findall(rb'Scenery_([A-Za-z0-9_]+)',f.read(300))
        if nm and b'CT_RoadA' in nm[0]:
            CPS.append((p,l))
            k+=1
    p+=8+l
def kids(s,e):
    while s+8<=e:
        i,l=struct.unpack_from('<II',D,s)
        if i==0: s+=8+l;continue
        if s+8+l>e+8: break
        yield i,s+8,l
        s+=8+l
def pick(vb,part):
    z=len(vb)-len(vb.lstrip(b'\x11'))
    for st in (36,24):
        pp=next((q for q in range(z,-1,-1) if (len(vb)-q)%st==0),None)
        if pp is None: continue
        nv=(len(vb)-pp)//st
        if max(part)>=nv: continue
        if all(all(abs(c)<20000 for c in struct.unpack_from('<3f',vb,pp+st*q)) for q in range(nv)): return st
    return 24
R=[0]*20;V=[];T=[];bad=0;ns=0
for cp in CPS[:40]:
    f.seek(o+cp[0]+8);D=f.read(cp[1])
    for i,s,l in kids(0,len(D)):
        if i!=0x80134010: continue
        for j,s2,l2 in kids(s,s+l):
            if j!=0x80134100: continue
            b02=b03=None;b01=[]
            for t,s3,l3 in kids(s2,s2+l2):
                if t==0x134b02: b02=D[s3:s3+l3]
                elif t==0x134b03: b03=D[s3:s3+l3]
                elif t==0x134b01: b01.append(D[s3:s3+l3])
            if not(b02 and b03): continue
            pd=len(b02)%96;N=(len(b02)-pd)//96
            cn=[struct.unpack_from('<I',b02,pd+96*n+32)[0]&0xFFFF for n in range(N)]
            tot=sum(cn)
            if 2*tot>len(b03): bad+=1;R[0]+=1;continue
            ix=struct.unpack('<%dH'%tot,b03[len(b03)-2*tot:])
            off=0;ns+=1
            for n in range(min(N,len(b01))):
                c=cn[n];part=ix[off:off+c];off+=c
                if c%3 or not part: bad+=1;R[1]+=1;continue
                SZ=pick(b01[n],part)
                vb=b01[n];z=len(vb)-len(vb.lstrip(b'\x11'))
                pp=next((q for q in range(z,-1,-1) if (len(vb)-q)%SZ==0),None)
                if pp is None: bad+=1;R[2]+=1;continue
                vb=vb[pp:];nv=len(vb)//SZ
                if max(part)>=nv: bad+=1;R[3]+=1;continue
                ok=True
                for q in range(nv):
                    x,y,z=struct.unpack_from('<3f',vb,SZ*q)
                    if not(abs(x)<20000 and abs(y)<20000 and abs(z)<20000) or (x!=x or y!=y or z!=z): ok=False;break
                if not ok:
                    if R[4]<3: print('TOLAK nv',nv,'len',len(b01[n]),'pad',pp,vb[:48].hex())
                    bad+=1;R[4]+=1;continue
                import math
                mxe=0
                for t in range(0,len(part),3):
                    P=[struct.unpack_from('<3f',vb,SZ*part[t+k]) for k in range(3)]
                    for k in range(3):
                        d=math.dist(P[k],P[(k+1)%3]); mxe=max(mxe,d)
                pass
                if mxe>150: bad+=1;R[5]+=1;continue
                V.append([struct.unpack_from('<3f',vb,SZ*q)+struct.unpack_from('<2f',vb,SZ*q+16)+(struct.unpack_from('<3f',vb,SZ*q+24) if SZ==36 else (0.,0.,1.)) for q in range(nv)]);T.append(part)
import statistics as st
mx0=st.median(a[0] for v in V for a in v);my0=st.median(a[1] for v in V for a in v)
K2=[i for i,v in enumerate(V) if abs(v[0][0]-mx0)<1500 and abs(v[0][1]-my0)<1500]
V=[V[i] for i in K2];T=[T[i] for i in K2]
A=[a for v in V for a in v]
if not A: print('kosong, bad=',bad);sys.exit()
mn=[min(a[i] for a in A) for i in range(3)];mx=[max(a[i] for a in A) for i in range(3)]
import statistics as st2
c=[st2.median(a[i] for a in A) for i in range(3)]
dd=sorted(max(abs(a[0]-c[0]),abs(a[1]-c[1])) for a in A)
sc=3/dd[int(len(dd)*0.9)]
G=[];cv=[];ci=[]
for vs,pt in zip(V,T):
    if cv and len(cv)+len(vs)>60000: G.append((cv,ci));cv=[];ci=[]
    b=len(cv)
    for a in vs: cv.append((a[3],a[4],a[5],a[6],a[7],(a[0]-c[0])*sc,(a[1]-c[1])*sc,(a[2]-c[2])*sc))
    ci+=[b+q for q in pt]
G.append((cv,ci));G=G[:32]
w=open(E('~/road.bin'),'wb');w.write(b'MWCR'+struct.pack('<2I',1,len(G)))
for cv,ci in G: w.write(struct.pack('<2I',len(cv),len(ci)))
for cv,ci in G:
    for v in cv: w.write(struct.pack('<8f',*v))
    w.write(struct.pack('<%dH'%len(ci),*ci))
w.close();shutil.copy(E('~/road.bin'),'/storage/emulated/0/Download/road.bin')
print('solid',ns,'bagian',len(V),'vtx',len(A),'tri',sum(len(t) for t in T)//3,'gagal',bad,'grup',len(G))
print('bbox min',['%.0f'%x for x in mn],'maks',['%.0f'%x for x in mx])

print('alasan',R[:6])