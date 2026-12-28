import os,re,struct,shutil
from collections import defaultdict
h=os.path.expanduser
d=open(h('~/BMWM3GTR_GEOM.BIN'),'rb').read()
FX,RX,HY,WZ,SC=1.60,-1.14,0.60,0.24,1.06
def kids(o,e):
    r=[]
    while o+8<=e:
        i,z=struct.unpack('<II',d[o:o+8]);r.append((i,o+8,z));o+=8+z
    return r
top=kids(0,len(d))[0]
sol=[k for k in kids(8,8+top[2]) if k[0]==0x80134010]
names=[]
for i,b,z in sol:
    nm=''
    for ci,cb,cz in kids(b,b+z):
        if ci==0x134011:
            m=re.search(rb'BMWM3GTR_[A-Z0-9_]+',d[cb:cb+cz]);nm=m.group().decode() if m else ''
    names.append(nm)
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
        if cnt[k] and max(ids)<nv:out.append((V,ids))
    return out
skip=re.compile(r'DAMAGE|DECAL|DRIVER|_FRONT_BRAKE|_REAR_BRAKE')
g=defaultdict(list)
for n,nm in enumerate(names):
    if nm and not skip.search(nm):g[re.sub(r'_[A-Z]$','',nm)].append((nm,n))
keep=[]
for v in g.values():
    m=min(x[0] for x in v);keep+=[n for nm,n in v if nm==m]
VV=[];II=[];bad=[]
def add(n,T,fl=False):
    ms=mesh(n)
    if ms is None:bad.append(names[n]);return
    for V,ids in ms:
        if fl and len(V)<=4:continue
        base=len(VV);VV.extend(T(s) for s in V);II.extend(i+base for i in ids)
idt=lambda s:(s[3],s[4],s[5],s[6],s[7],s[0],s[1],s[2])
tires=[n for n in keep if 'TIRE' in names[n]]
for n in keep:
    if n not in tires:add(n,idt)
for n in tires:
    for x in (FX,RX):
        add(n,lambda s,x=x:(s[3],s[4],s[5],-s[6],s[7],s[0]*SC+x,HY+0.23*SC-s[1]*SC,s[2]*SC+WZ),True)
        add(n,lambda s,x=x:(s[3],s[4],s[5],s[6],s[7],s[0]*SC+x,s[1]*SC-HY-0.23*SC,s[2]*SC+WZ),True)
print('solid',len(keep),' '.join(names[n][9:] for n in keep))
print('dilewati',bad)
print('vertex',len(VV),'segitiga',len(II)//3)
if len(VV)<65536:
    out=b'MWCR'+struct.pack('<IIII',1,1,len(VV),len(II))+b''.join(struct.pack('<8f',*v) for v in VV)+struct.pack('<%dH'%len(II),*II)
    open(h('~/car.bin'),'wb').write(out)
    shutil.copy(h('~/car.bin'),'/storage/emulated/0/Download/car.bin')
    print('ukuran',len(out))
