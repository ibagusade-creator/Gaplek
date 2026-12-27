import struct,os,io
from PIL import Image
E=os.path.expanduser
D=open(E('~/gtpk0.bin'),'rb').read()
def ch(t):
    s=D.find(struct.pack('<I',t));z=struct.unpack_from('<I',D,s+4)[0];return D[s+8:s+8+z]
A=ch(0x33310004);B=ch(0x33320002)
def dds(W,H,cc,data):
    return b'DDS '+struct.pack('<7I',124,0x81007,H,W,len(data),0,1)+b'\0'*44+struct.pack('<2I4s5I',32,4,cc,0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)+data
N=['MILESTONE_RACING','COPS_TAKENOUT_ICON','SOFTEDGE_BOX','DAMAGE0','BOUNTY_ICON_COAST','MODE_ICON_DRAG']
S=Image.new('RGB',(6*130,3*130),(60,60,60));c=0
for i in range(len(A)//124):
    r=A[124*i:124*i+124];w=struct.unpack('<31I',r)
    nm=r[12:36].split(b'\0')[0].decode('latin1')
    if not any(nm.startswith(n) for n in N) or r[74]!=0x24: continue
    W,H=struct.unpack_from('<HH',r,68);d=B[w[12]:w[12]+w[14]]
    a=Image.open(io.BytesIO(dds(W,H,b'DXT5',d))).convert('RGBA').resize((128,128))
    S.paste(a,(c*130,0),a)
    S.paste(a.split()[3].convert('RGB'),(c*130,130))
    cf=b''.join(d[k:k+8] for k in range(0,len(d),16))
    b=Image.open(io.BytesIO(dds(W,H,b'DXT1',cf))).convert('RGB').resize((128,128))
    S.paste(b,(c*130,260));c+=1
    if c==6:break
S.save('/storage/emulated/0/Download/MW_tex/sheet6.png');print('ok',c)
