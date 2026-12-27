import os,struct
from PIL import Image,ImageDraw
d=open(os.path.expanduser('~/BMWM3GTR_GEOM.BIN'),'rb').read()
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
ix=d[b03[1]+8:b03[1]+b03[2]];pos=0;tris=[]
for k in range(13):
    raw=d[b01[k][1]:b01[k][1]+b01[k][2]];p=0
    while raw[p]==0x11:p+=1
    nv=-(-(len(raw)-p)//32);p=len(raw)-32*nv
    V=[struct.unpack_from('<3f',raw,p+32*j) for j in range(nv)]
    ids=struct.unpack_from('<%dH'%cnt[k],ix,pos*2);pos+=cnt[k]
    print('bagian',k,'vertex',nv,'indeks',cnt[k],'maks',max(ids))
    for t in range(0,len(ids)-2,3):
        if max(ids[t:t+3])<nv:tris.append([V[i] for i in ids[t:t+3]])
print('segitiga',len(tris))
def view(ax,ay,az,W,H):
    im=Image.new('RGB',(W,H),(25,25,30));g=ImageDraw.Draw(im)
    xs=[v[ax] for t in tris for v in t];ys=[v[ay] for t in tris for v in t]
    sc=min((W-20)/(max(xs)-min(xs)),(H-20)/(max(ys)-min(ys)));mx=min(xs);my=max(ys)
    for t in sorted(tris,key=lambda t:sum(v[az] for v in t)):
        a=[t[1][j]-t[0][j] for j in range(3)];b=[t[2][j]-t[0][j] for j in range(3)]
        n=[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
        l=(sum(x*x for x in n)**.5) or 1;sh=int(70+160*abs((n[0]*.4+n[1]*-.5+n[2]*.7)/l))
        g.polygon([(10+(v[ax]-mx)*sc,10+(my-v[ay])*sc) for v in t],fill=(sh,sh,sh))
    return im
o=Image.new('RGB',(1500,420))
o.paste(view(0,2,1,640,420),(0,0));o.paste(view(0,1,2,520,420),(640,0));o.paste(view(1,2,0,340,420),(1160,0))
o.save('/storage/emulated/0/Download/GTR_view.png')
