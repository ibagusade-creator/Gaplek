import os,re,struct
from PIL import Image
h=os.path.expanduser('~/')
base={}
for l in open(h+'mw_list.txt'):
    m=re.match(r'(\d+) (\d+) NFS/ZZDATA(\d+)\.BIN',l)
    if m: base[int(m[3])]=int(m[2])*2048
ix={int(r[0],16):r for r in (l.strip().split(',') for l in open(h+'mw_idx.csv'))}
def H(s):
    v=0xFFFFFFFF
    for c in s.encode(): v=(v*33+c)&0xFFFFFFFF
    return v
def cari(d,o,e,id):
    while o+8<=e:
        i,s=struct.unpack_from('<II',d,o); b=o+8
        if i==id: return b,s
        if i&0x80000000 and b+s<=e:
            x=cari(d,b,b+s,id)
            if x: return x
        o=b+s
def huff(x):
    assert x[:4]==b'HUFF'
    d=x[16:]+bytes(8); pos=0
    def g(n):
        nonlocal pos
        v=0
        for _ in range(n):
            v=v*2+((d[pos>>3]>>(7-(pos&7)))&1); pos+=1
        return v
    def num():
        n=2
        while not g(1):
            n+=1; assert n<32
        return g(n)+(1<<n)-4
    jenis=g(16); assert jenis==0x30fb, hex(jenis)
    n=g(24); tanda=g(8)
    jml=[0]; kode=0; L=0
    while True:
        L+=1; c=num(); jml.append(c); kode=kode*2+c
        assert L<=16
        if c and (kode<<(16-L))&0xffff==0: break
    pakai=[False]*256; sim=[]; s=255
    for _ in range(sum(jml)):
        k=num()+1
        while k:
            s=(s+1)&255
            if not pakai[s]: k-=1
        pakai[s]=True; sim.append(s)
    tab={}; c=0; i=0
    for l in range(1,len(jml)):
        for _ in range(jml[l]): tab[(l,c)]=sim[i]; c+=1; i+=1
        c*=2
    o=bytearray()
    while True:
        c=0; l=0
        while (l,c) not in tab:
            c=c*2+g(1); l+=1; assert l<=16
        s=tab[(l,c)]
        if s!=tanda: o.append(s)
        else:
            r=num()
            if r: o+=bytes([o[-1]])*r
            elif g(1): break
            else: o.append(g(8))
        assert len(o)<=n
    assert len(o)==n
    return bytes(o)
r=ix[H('CARS\\BMWM3GTRE46\\VINYLS.BIN')]
f=open(__import__('os').environ.get('ISO','/storage/emulated/0/MostWanted/NFSBLACKp.iso'),'rb')
f.seek(base[int(r[1])]+int(r[2])*2048); d=f.read(int(r[3]))
b,s=cari(d,0,len(d),0x33310003)
T={t[0]:t for t in (struct.unpack_from('<6I',d,b+i*24) for i in range(s//24))}
t=T[H('BMWM3GTRE46_PSRTEST')]
o=huff(d[t[1]:t[1]+t[2]]); assert len(o)==263352
px=bytearray(512*512)
for y in range(512):
    for x in range(512):
        i=0
        for j in range(9): i|=((x>>j)&1)<<(2*j)|((y>>j)&1)<<(2*j+1)
        px[y*512+x]=o[i]
pal=o[262144:263168]
P=[(pal[4*k+2],pal[4*k+1],pal[4*k],pal[4*k+3]) for k in range(256)]
im=Image.new('RGBA',(512,512)); im.putdata([P[c] for c in px])
m=im.split()[3].point(lambda v:min(255,v*255//101))
hasil=Image.composite(im.convert('RGB'),Image.new('RGB',(512,512),(176,176,176)),m).convert('RGBA')
car=bytearray(open(h+'car4.bin','rb').read()); tex=bytearray(open(h+'tex4.bin','rb').read())
np_=struct.unpack_from('<I',car,8)[0]
at=len(car)-4*np_
tid=list(struct.unpack_from('<%di'%np_,car,at))
nt=struct.unpack_from('<I',tex,4)[0]
assert tid.count(-1)==1,'GAGAL: bagian cat'
tid[tid.index(-1)]=nt
struct.pack_into('<%di'%np_,car,at,*tid)
struct.pack_into('<I',tex,4,nt+1)
tex+=struct.pack('<2I',512,512)+hasil.tobytes()
open(h+'car.bin','wb').write(car); open(h+'tex.bin','wb').write(tex)
