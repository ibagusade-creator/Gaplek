import struct,os
from PIL import Image
E=os.path.expanduser
D=open(E('~/gtpk0.bin'),'rb').read()
def ch(t):
    s=D.find(struct.pack('<I',t));z=struct.unpack_from('<I',D,s+4)[0];return D[s+8:s+8+z]
A=ch(0x33310004);B=ch(0x33320002)
T={'cc772afb','4c95c6f8','721aff7c','bd1f0e0a','d195be56','1b049702','7b220ddf'}
os.makedirs('/storage/emulated/0/Download/MW_tex',exist_ok=True)
for i in range(len(A)//124):
    r=A[124*i:124*i+124];w=struct.unpack('<31I',r);h='%08x'%w[9]
    if h not in T: continue
    W,H=struct.unpack_from('<HH',r,68)
    nm=r[12:36].split(b'\0')[0].decode('latin1')
    print(h,nm,W,H,'fmt %02x'%r[74],'off',w[12],'sz',w[14],'w13-17',[hex(x) for x in w[13:19]])
    if h in('1b049702','7b220ddf'):
        try:
            im=Image.open(E('~/tex_gtpk0/%s.dds'%h));im.convert('RGBA').save('/storage/emulated/0/Download/MW_tex/%s.png'%h);print(' png ok',im.size)
        except Exception as e: print(' png gagal',e)
