import os,re,io,struct,shutil
from collections import defaultdict
from PIL import Image
h=os.path.expanduser
d=open(h('~/BMWM3GTRE46_GEOM.BIN'),'rb').read()
FX,RX,HY,WZ,SC=1.60,-1.14,0.60,0.24,1.06
def kids(o,e):
    r=[]
    while o+8<=e:
        i,z=struct.unpack('<II',d[o:o+8]);r.append((i,o+8,z));o+=8+z
    return r
top=kids(0,len(d))[0]
sol=[k for k in kids(8,8+top[2]) if k[0]==0x80134010]
names=[];TX=[]
for i,b,z in sol:
    nm='';T=[]
    for ci,cb,cz in kids(b,b+z):
        if ci==0x134011:
            m=re.search(rb'BMWM3[A-Z0-9]*_[A-Z0-9_]+',d[cb:cb+cz]);nm=m.group().decode() if m else ''
        if ci==0x134012 and not T:
            T=['%08x'%struct.unpack_from('<I',d,cb+k)[0] for k in range(0,cz-3,8)]
    names.append(nm);TX.append(T)
TD=h('~/tex_9c13b48d')
def dds(W,H,cc,p):
    return b'DDS '+struct.pack('<7I',124,0x81007,H,W,len(p),0,1)+b'\0'*44+struct.pack('<2I4s5I',32,4,cc,0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)+p
texid={};texdat=[]
def tex(th):
    if th in texid:return texid[th]
    p=TD+'/'+th+'.bin';r=-1
    if os.path.exists(p):
        t=open(p,'rb').read();hd=t[-184:];px=t[:-184]
        W,H=struct.unpack('<HH',hd[68:72]);f=hd[74]
        if f in(0x22,0x24) and W>=32 and H>=32:
            im=Image.open(io.BytesIO(dds(W,H,b'DXT1' if f==0x22 else b'DXT3',px))).convert('RGBA')
            texdat.append((W,H,im.tobytes()));r=len(texdat)-1
    texid[th]=r;return r
def mesh(n):
    i,b,z=sol[n];c=[k for k in kids(b,b+z) if k[0]==0x80134100]
    if not c:return []
    ks=kids(c[0][1],c[0][1]+c[0][2])
    b02=[k for k in ks if k[0]==0x134b02];b03=[k for k in ks if k[0]==0x134b03];b01=[k for k in ks if k[0]==0x134b01]
    if not b02 or not b03 or (b02[0][2]-4)%96:return None
    np_=(b02[0][2]-4)//96
    if np_!=len(b01):return None
    cnt=[struct.unpack_from('<I',d,b02[0][1]+4+96*k+32)[0]&0xffff for k in range(np_)]
    ix=d[b03[0][1]:b03[0][1]+b03[0][2]];pos=0
    while pos<len(ix) and ix[pos]==0x11:pos+=1
    out=[]
    for k in range(np_):
        raw=d[b01[k][1]:b01[k][1]+b01[k][2]];q=0
        while q<len(raw) and raw[q]==0x11:q+=1
        nv=-(-(len(raw)-q)//32);q=len(raw)-32*nv
        V=[struct.unpack_from('<8f',raw,q+32*j) for j in range(nv)]
        ids=struct.unpack_from('<%dH'%cnt[k],ix,pos);pos+=cnt[k]*2
        d9=struct.unpack_from('<I',d,b02[0][1]+4+96*k+36)[0]&255
        T=TX[n];th=T[d9] if d9<len(T) else ''
        if cnt[k] and max(ids)<nv:
            U=[V[j] for j in set(ids)]
            if max(v[3] for v in U)-min(v[3] for v in U)<0.25 and max(v[4] for v in U)-min(v[4] for v in U)<0.25:th=''
            out.append((V,ids,th))
    return out
skip=re.compile(r'DAMAGE|DECAL|DRIVER|_FRONT_BRAKE|_REAR_BRAKE')
g=defaultdict(list)
for n,nm in enumerate(names):
    if nm and not skip.search(nm):g[re.sub(r'_[A-Z]$','',nm)].append((nm,n))
keep=[]
for v in g.values():
    m=min(x[0] for x in v);keep+=[n for nm,n in v if nm==m]
P=defaultdict(lambda:([],[]));bad=[]
def add(n,T,fl=False):
    ms=mesh(n)
    if ms is None:bad.append(names[n]);return
    for V,ids,th in ms:
        if fl and len(V)<=4:continue
        k=tex(th) if th else -1
        if k<0:
            nm=names[n]
            if th=='e7b4b9f4' or 'TIRE' in nm:k=-2
            elif 'BRAKELIGHT' in nm:k=-6
            elif 'HEADLIGHT' in nm and 'GLASS' in nm:k=-5
            elif 'WINDOW' in nm or 'GLASS' in nm:k=-3
            elif th=='' or th=='de3ad3c6':k=-1
            else:k=-4
        a,b=P.setdefault(k,([],[]));base=len(a);a.extend(T(s) for s in V);b.extend(i+base for i in ids)
        if k in (-4,0,1,2):print('BB',names[n],k,len(V),*['%.2f/%.2f'%(min(q[i] for q in a[base:]),max(q[i] for q in a[base:])) for i in (5,6,7)])
idt=lambda s:(s[3],s[4],s[5],s[6],s[7],s[0],s[1],s[2])
tires=[n for n in keep if 'TIRE' in names[n]]
for n in keep:
    if n not in tires:add(n,idt)
for n in tires:
    for x in (FX,RX):
        add(n,lambda s,x=x:(s[3],s[4],s[5],-s[6],s[7],s[0]*SC+x,HY+0.23*SC-s[1]*SC,s[2]*SC+WZ),True)
        add(n,lambda s,x=x:(s[3],s[4],s[5],s[6],s[7],s[0]*SC+x,s[1]*SC-HY-0.23*SC,s[2]*SC+WZ),True)
ks=sorted(P)
out=b'MWCR'+struct.pack('<II',1,len(ks))+b''.join(struct.pack('<II',len(P[k][0]),len(P[k][1])) for k in ks)
for k in ks:
    out+=b''.join(struct.pack('<8f',*v) for v in P[k][0])+struct.pack('<%dH'%len(P[k][1]),*P[k][1])
out+=b''.join(struct.pack('<i',k) for k in ks)
tb=b'MWTX'+struct.pack('<I',len(texdat))+b''.join(struct.pack('<II',W,H)+px for W,H,px in texdat)
open(h('~/car4.bin'),'wb').write(out);open(h('~/tex4.bin'),'wb').write(tb)
for f in('car4.bin','tex4.bin'):shutil.copy(h('~/'+f),'/storage/emulated/0/Download/'+f)
print('dilewati',bad)
print('tekstur',{k:v for k,v in texid.items()},[(W,H) for W,H,_ in texdat])
for k in ks:print('bagian tex',k,'vertex',len(P[k][0]),'segitiga',len(P[k][1])//3)
print('car2',len(out),'tex',len(tb))
from collections import Counter
C=Counter()
for n in keep:
    for V,ids,th in (mesh(n) or []):
        if th and texid.get(th,-1)<0: C[th]+=len(V)
print('TANPA TEKSTUR, per hash (vertex):')
for th,c in C.most_common(12):
    print(th,c,'TPK:','ada' if os.path.exists(TD+'/'+th+'.bin') else 'tdk')
