import re,struct,os
h=os.path.expanduser
d=open(h('~/BMWM3GTR_GEOM.BIN'),'rb').read()
def kids(o,e):
    r=[]
    while o+8<=e:
        i,z=struct.unpack('<II',d[o:o+8]);r.append((i,o+8,z));o+=8+z
    return r
top=kids(0,len(d))[0]
for i,b,z in [k for k in kids(8,8+top[2]) if k[0]==0x80134010]:
    K=kids(b,b+z);nm='';T=[]
    for ci,cb,cz in K:
        if ci==0x134011:
            m=re.search(rb'BMWM3GTR_[A-Z0-9_]+',d[cb:cb+cz]);nm=m.group().decode() if m else ''
        if ci==0x134012 and not T:T=['%08x'%struct.unpack_from('<I',d,cb+k)[0] for k in range(0,cz-3,8)]
    if not nm.endswith(('BODY_B','INTERIOR_B')):continue
    c=[k for k in K if k[0]==0x80134100]
    ks=kids(c[0][1],c[0][1]+c[0][2])
    b02=[k for k in ks if k[0]==0x134b02][0];b03=[k for k in ks if k[0]==0x134b03][0];b01=[k for k in ks if k[0]==0x134b01]
    ix=d[b03[1]:b03[1]+b03[2]];pos=0
    while pos<len(ix) and ix[pos]==0x11:pos+=1
    print('==',nm)
    for k in range((b02[2]-4)//96):
        w=struct.unpack_from('<24I',d,b02[1]+4+96*k)
        n=w[8]&0xffff
        raw=d[b01[k][1]:b01[k][1]+b01[k][2]];q=0
        while q<len(raw) and raw[q]==0x11:q+=1
        nv=-(-(len(raw)-q)//32);q=len(raw)-32*nv
        V=[struct.unpack_from('<8f',raw,q+32*j) for j in range(nv)]
        ids=struct.unpack_from('<%dH'%n,ix,pos);pos+=n*2
        if not n or max(ids)>=nv: print(k,'rusak');continue
        U=[V[j] for j in set(ids)]
        r=lambda c:'%.1f..%.1f'%(min(v[c] for v in U),max(v[c] for v in U))
        t=T[w[9]&255] if (w[9]&255)<len(T) else '-'
        print(k,t,'idx',n,'| x',r(0),'y',r(1),'z',r(2),'| u',r(3),'v',r(4))
