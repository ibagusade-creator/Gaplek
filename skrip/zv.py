import os,struct
d=open(os.path.expanduser('~/BMWM3GTR_GEOM.BIN'),'rb').read()
b=28560
mn=struct.unpack('<3f',d[b+0x20:b+0x2c]);mx=struct.unpack('<3f',d[b+0x30:b+0x3c])
print('bbox',[round(x,3) for x in mn],[round(x,3) for x in mx])
o=29272;e=178304
while o+8<=e:
    i,s=struct.unpack('<II',d[o:o+8]);b=o+8
    body=d[b:b+s]
    if i==0x134b02:
        w=struct.unpack('<%dI'%(len(body)//4),body[:len(body)//4*4])
        for r in range(0,len(w),8):print('b02 %3d'%(r*4),' '.join('%08x'%x for x in w[r:r+8]))
    if i==0x134b01:
        p=0
        while p<len(body) and body[p]==0x11:p+=1
        pl=body[p:];res=[]
        for st in range(12,65,4):
            for off in range(0,st-11,4):
                n=min(len(pl)//st,100)
                if n<1:continue
                ok=0
                for k in range(n):
                    v=struct.unpack_from('<3f',pl,k*st+off)
                    if all(mn[j]-0.1<=v[j]<=mx[j]+0.1 for j in range(3)):ok+=1
                res.append((ok/n,st,off))
        res.sort(reverse=True)
        print('b01 @%d size %d pad %d best'%(o,s,p),[(round(a,2),st,of) for a,st,of in res[:3]],pl[:32].hex(' '))
    o=b+s
