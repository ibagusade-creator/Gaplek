import struct,os
from PIL import Image,ImageDraw
E=os.path.expanduser
T=[]
for k in (0,1):
    D=open(E('~/gtpk%d.bin'%k),'rb').read()
    def ch(t):
        s=D.find(struct.pack('<I',t));z=struct.unpack_from('<I',D,s+4)[0];return D[s+8:s+8+z]
    A=ch(0x33310004)
    for i in range(len(A)//124):
        r=A[124*i:124*i+124];W,H=struct.unpack_from('<HH',r,68)
        h='%08x'%struct.unpack_from('<I',r,36)[0]
        nm=r[12:36].split(b'\0')[0].decode('latin1')
        if r[74] in(0x22,0x24) and W>=64 and H>=64 and os.path.exists(E('~/tex_gtpk%d/%s.dds'%(k,h))):
            T.append((k,h,nm,W,H))
print('kandidat',len(T))
T=T[:30];S=Image.new('RGB',(6*130,5*142),'gray');d=ImageDraw.Draw(S)
for n,(k,h,nm,W,H) in enumerate(T):
    try: im=Image.open(E('~/tex_gtpk%d/%s.dds'%(k,h))).convert('RGB').resize((128,128))
    except Exception as e: continue
    x,y=(n%6)*130,(n//6)*142;S.paste(im,(x,y));d.text((x,y+129),nm[:20],fill='white')
    print(n,k,h,nm,W,H)
S.save('/storage/emulated/0/Download/MW_tex/sheet.png')
