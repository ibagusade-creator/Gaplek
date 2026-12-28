import struct,os
from PIL import Image,ImageDraw
E=os.path.expanduser
D=open(E('~/gtpk0.bin'),'rb').read()
def ch(t):
    s=D.find(struct.pack('<I',t));z=struct.unpack_from('<I',D,s+4)[0];return D[s+8:s+8+z]
A=ch(0x33310004);B=ch(0x33320002)
bm={'cc772afb','4c95c6f8','721aff7c','bd1f0e0a','d195be56'}
ok=bad=0;fm={}
S=Image.new('RGB',(5*260,2*276),'gray');d=ImageDraw.Draw(S);n=0
for i in range(len(A)//124):
    r=A[124*i:124*i+124];w=struct.unpack('<31I',r);h='%08x'%w[9]
    W,H=struct.unpack_from('<HH',r,68);f=r[74]
    if w[15]==0x400:
        g=(w[13]%1024==0 and w[13]+1024<=25600 and any(B[w[13]:w[13]+1024]))
        ok+=g;bad+=(not g)
        fm[f]=fm.get(f,0)+1
        if not g: print('palet aneh',h,w[13],f)
    if h in bm and W*H==w[14]:
        pal=B[w[13]:w[13]+1024];px=B[w[12]:w[12]+W*H]
        for row,order in enumerate(('BGRA','RGBA')):
            P=[]
            for k in range(256):
                c=pal[4*k:4*k+4]
                P.append((c[2],c[1],c[0]) if order=='BGRA' else (c[0],c[1],c[2]))
            im=Image.new('RGB',(W,H));im.putdata([P[b] for b in px])
            im=im.resize((256,256));S.paste(im,(n*260,row*276));d.text((n*260,row*276+257),h+' '+order+' f%02x'%f,fill='white')
        n+=1
print('palet ok',ok,'aneh',bad,'format ber-palet',{hex(a):b for a,b in fm.items()})
S.save('/storage/emulated/0/Download/MW_tex/sheet2.png')
