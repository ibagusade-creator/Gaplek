import os,struct
d=open(os.path.expanduser('~/BMWM3GTR_GEOM.BIN'),'rb').read()
def kids(o,e):
    r=[]
    while o+8<=e:
        i,z=struct.unpack('<II',d[o:o+8]);r.append((i,o+8,z));o+=8+z
    return r
top=kids(0,len(d))[0]
sol=[k for k in kids(8,8+top[2]) if k[0]==0x80134010]
def rows(body,start,end):
    for o in range(start,end,16):
        print('%02x:'%o,' '.join('%g'%x for x in struct.unpack_from('<4f',body,o)))
for n in (5,26,34,46):
    i,b,z=sol[n];print('solid',n)
    for ci,cb,cz in kids(b,b+z):
        if ci==0x134011:rows(d[cb:cb+cz],0x38,0xb0)
        if ci==0x13401a and n==5:
            print('13401a');rows(d[cb:cb+cz],0,320)
