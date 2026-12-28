import os,io,struct
from PIL import Image,ImageDraw
E=os.path.expanduser
def dds(W,H,cc,d):
    return b'DDS '+struct.pack('<7I',124,0x81007,H,W,len(d),0,1)+b'\0'*44+struct.pack('<2I4s5I',32,4,cc,0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)+d
Hs=['097b4e57','3118375d','33ccb33d','4174a2dd','59c6830a','817c7332']
S=Image.new('RGB',(6*130,3*142),(60,60,60));dr=ImageDraw.Draw(S)
for c,h in enumerate(Hs):
    p=E('~/tex_766e0f1e/%s.bin'%h)
    if not os.path.exists(p): print(h,'tdk-ada');continue
    t=open(p,'rb').read();hd=t[-184:];px=t[:-184]
    W,H=struct.unpack('<HH',hd[68:72]);f=hd[74]
    print(h,W,H,'fmt %02x'%f,'px',len(px))
    dr.text((c*130,3*142-12),h+' f%02x'%f,fill='white')
    if f==0x22:
        im=Image.open(io.BytesIO(dds(W,H,b'DXT1',px))).convert('RGB').resize((128,128));S.paste(im,(c*130,0))
    elif f==0x24:
        for r,cc in ((0,b'DXT5'),(1,b'DXT3')):
            a=Image.open(io.BytesIO(dds(W,H,cc,px))).convert('RGBA').resize((128,128))
            if r==0: S.paste(a.convert('RGB'),(c*130,0))
            S.paste(a.split()[3].convert('RGB'),(c*130,(1+r)*142))
S.save('/storage/emulated/0/Download/MW_tex/sheet7.png')
