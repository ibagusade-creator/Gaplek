import struct,os
from PIL import Image,ImageDraw
E=os.path.expanduser
D=open(E('~/gtpk0.bin'),'rb').read()
def ch(t):
    s=D.find(struct.pack('<I',t));z=struct.unpack_from('<I',D,s+4)[0];return D[s+8:s+8+z]
A=ch(0x33310004);B=ch(0x33320002)
bm=['721aff7c','cc772afb','4c95c6f8','bd1f0e0a']
def unsw(px,W,H):
    k=min(W,H).bit_length()-1;o=bytearray(W*H)
    for y in range(H):
        for x in range(W):
            i=0
            for j in range(k): i|=((x>>j)&1)<<(2*j)|((y>>j)&1)<<(2*j+1)
            hi=(x>>k) if W>H else (y>>k)
            o[y*W+x]=px[i|(hi<<(2*k))]
    return bytes(o)
sw=lambda k:(k&~0x18)|((k&8)<<1)|((k&16)>>1)
S=Image.new('RGB',(4*204,3*220),'gray');d=ImageDraw.Draw(S);n=0
for i in range(len(A)//124):
    r=A[124*i:124*i+124];w=struct.unpack('<31I',r);h='%08x'%w[9]
    if h not in bm: continue
    W,H=struct.unpack_from('<HH',r,68)
    pal=B[w[13]:w[13]+1024];px=B[w[12]:w[12]+W*H]
    print(h,W,H,'indeks unik',len(set(px)),'palet unik',len({pal[4*k:4*k+4] for k in range(256)}))
    P0=[(pal[4*k+2],pal[4*k+1],pal[4*k]) for k in range(256)]
    P1=[P0[sw(k)] for k in range(256)]
    m=unsw(px,W,H)
    for row,(q,P,t) in enumerate(((m,P0,'morton'),(m,P1,'morton+clut'),(px,P1,'linear+clut'))):
        im=Image.new('RGB',(W,H));im.putdata([P[b] for b in q])
        sc=min(200/W,200/H);im=im.resize((max(1,int(W*sc)),max(1,int(H*sc))))
        S.paste(im,(n*204,row*220));d.text((n*204,row*220+205),h+' '+t,fill='white')
    n+=1
S.save('/storage/emulated/0/Download/MW_tex/sheet4.png');print('ok')
