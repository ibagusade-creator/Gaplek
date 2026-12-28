import re,struct,os
h=os.path.expanduser
d=open(h('~/BMWM3GTR_GEOM.BIN'),'rb').read()
def kids(o,e):
    r=[]
    while o+8<=e:
        i,z=struct.unpack('<II',d[o:o+8]);r.append((i,o+8,z));o+=8+z
    return r
top=kids(0,len(d))[0]
sol=[k for k in kids(8,8+top[2]) if k[0]==0x80134010]
N={'33ccb33d','4174a2dd','3118375d'}
for i,b,z in sol:
    nm='';T=[]
    for ci,cb,cz in kids(b,b+z):
        if ci==0x134011:
            m=re.search(rb'BMWM3GTR_[A-Z0-9_]+',d[cb:cb+cz]);nm=m.group().decode() if m else ''
        if ci==0x134012 and not T:T=['%08x'%struct.unpack_from('<I',d,cb+k)[0] for k in range(0,cz-3,8)]
    c=[k for k in kids(b,b+z) if k[0]==0x80134100]
    if not c:continue
    b02=[k for k in kids(c[0][1],c[0][1]+c[0][2]) if k[0]==0x134b02]
    if not b02 or (b02[0][2]-4)%96:continue
    for k in range((b02[0][2]-4)//96):
        w=struct.unpack_from('<24I',d,b02[0][1]+4+96*k)
        t=T[w[9]&255] if (w[9]&255)<len(T) else '-'
        if t in N: print(nm[9:30],k,'n',len(T),t,'w8-11:',' '.join('%x'%x for x in w[8:12]))
