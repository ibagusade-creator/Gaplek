import os,re,struct
d=open(os.path.expanduser('~/BMWM3GTR_GEOM.BIN'),'rb').read()
def kids(o,e):
    r=[]
    while o+8<=e:
        i,z=struct.unpack('<II',d[o:o+8]);r.append((i,o+8,z));o+=8+z
    return r
top=kids(0,len(d))[0]
sol=[k for k in kids(8,8+top[2]) if k[0]==0x80134010]
for n,(i,b,z) in enumerate(sol):
    ks=kids(b,b+z);nm='-'
    for ci,cb,cz in ks:
        if ci==0x134011:
            t=re.findall(rb'[A-Z0-9_]{5,}',d[cb:cb+cz]);nm=t[0].decode()[-22:] if t else '-'
    for ci,cb,cz in ks:
        if ci==0x13401a:
            for r in range(cz//80):
                t=struct.unpack_from('<3f',d,cb+80*r+0x40)
                print(n,nm,'%08x'%struct.unpack_from('<I',d,cb+80*r)[0],'%.3f %.3f %.3f'%t)
