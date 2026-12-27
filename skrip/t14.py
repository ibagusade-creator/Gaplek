import struct,os
from PIL import Image,ImageDraw
E=os.path.expanduser
D=open(E('~/gtpk0.bin'),'rb').read()
def ch(t):
    s=D.find(struct.pack('<I',t));z=struct.unpack_from('<I',D,s+4)[0];return D[s+8:s+8+z]
A=ch(0x33310004);B=ch(0x33320002)
bm=['cc772afb','4c95c6f8','721aff7c','bd1f0e0a','d195be56']
def unsw(px,W,H,sw):
    k=min(W,H).bit_length()-1;o=bytearray(W*H)
    for y in range(H):
        for x in range(W):
            a,b=(x,y) if not sw else (y,x)
            i=0
            for j in range(k): i|=((a>>j)&1)<<(2*j)|((b>>j)&1)<<(2*j+1)
            hi=(x>>k) if W>H else (y>>k)
            o[y*W+x]=px[i|(hi<<(2*k))]
    return o
S=Image.new('RGB',(5*260,2*276),'gray');d=ImageDraw.Draw(S);n=0
for i in range(len(A)//124):
    r=A[124*i:124*i+124];w=struct.unpack('<31I',r);h='%08x'%w[9]
    if h not in bm: continue
    W,H=struct.unpack_from('<HH',r,68)
    pal=B[w[13]:w[13]+1024];px=B[w[12]:w[12]+W*H]
    P=[(pal[4*k+2],pal[4*k+1],pal[4*k]) for k in range(256)]
    for row in (0,1):
        q=unsw(px,W,H,row)
        im=Image.new('RGB',(W,H));im.putdata([P[b] for b in q])
        sc=min(256/W,256/H);im=im.resize((int(W*sc),int(H*sc)))
        S.paste(im,(n*260,row*276));d.text((n*260,row*276+257),'%s %dx%d sw%d'%(h,W,H,row),fill='white')
    n+=1
S.save('/storage/emulated/0/Download/MW_tex/sheet3.png');print('ok')
