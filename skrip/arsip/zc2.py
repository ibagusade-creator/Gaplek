import os,struct,shutil
h=os.path.expanduser
d=open(h('~/BMWM3GTR_GEOM.BIN'),'rb').read()
o0=28544;s=215548
def kids(o,e):
    r=[]
    while o+8<=e:
        i,z=struct.unpack('<II',d[o:o+8]);r.append((i,o+8,z));o+=8+z
    return r
c=[k for k in kids(o0+8,o0+8+s) if k[0]==0x80134100][0]
ks=kids(c[1],c[1]+c[2])
b02=[k for k in ks if k[0]==0x134b02][0];b03=[k for k in ks if k[0]==0x134b03][0]
b01=[k for k in ks if k[0]==0x134b01]
cnt=[struct.unpack_from('<I',d,b02[1]+4+96*k+32)[0]&0xffff for k in range(13)]
ix=d[b03[1]+8:b03[1]+b03[2]];pos=0;P=[];us=[];vs=[]
for k in range(13):
    raw=d[b01[k][1]:b01[k][1]+b01[k][2]];p=0
    while raw[p]==0x11:p+=1
    nv=-(-(len(raw)-p)//32);p=len(raw)-32*nv
    vb=b''
    for j in range(nv):
        x,y,z,u,v,nx,ny,nz=struct.unpack_from('<8f',raw,p+32*j)
        vb+=struct.pack('<8f',u,v,nx,ny,nz,x,y,z);us.append(u);vs.append(v)
    ids=ix[pos*2:(pos+cnt[k])*2];pos+=cnt[k]
    P.append((nv,cnt[k],vb,ids))
out=b'MWCR'+struct.pack('<II',1,len(P))
for nv,ni,vb,ids in P:out+=struct.pack('<II',nv,ni)
for nv,ni,vb,ids in P:out+=vb+ids
open(h('~/car.bin'),'wb').write(out)
shutil.copy(h('~/car.bin'),'/storage/emulated/0/Download/car.bin')
print('ukuran',len(out),'u',round(min(us),3),round(max(us),3),'v',round(min(vs),3),round(max(vs),3))
