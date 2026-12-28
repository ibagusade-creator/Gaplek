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
    for ci,cb,cz in kids(b,b+z):
        if ci==0x134011:
            body=d[cb:cb+cz]
            mn=struct.unpack_from('<3f',body,0x20);mx=struct.unpack_from('<3f',body,0x30)
            nm=[t.decode() for t in re.findall(rb'[A-Z0-9_]{5,}',body)]
            c=[(mn[j]+mx[j])/2 for j in range(3)];s=[mx[j]-mn[j] for j in range(3)]
            print('%2d %6d %-26s c=%5.2f %5.2f %5.2f s=%4.2f %4.2f %4.2f'%(n,z,(nm[0] if nm else '-')[:26],*c,*s))
