# pakai: python3 05_matahari.py folder_hasil -> matahari.bin
import os,re,struct,io,sys
from PIL import Image
h=os.path.expanduser('~/')
base={}
for l in open(h+'mw_list.txt'):
    m=re.match(r'(\d+) (\d+) NFS/ZZDATA(\d+)\.BIN',l)
    if m: base[int(m[3])]=int(m[2])*2048
r=next(x for x in (l.strip().split(',') for l in open(h+'mw_idx.csv')) if x[0]=='5a914411')
f=open(__import__('os').environ.get('ISO','/storage/emulated/0/MostWanted/NFSBLACKp.iso'),'rb')
f.seek(3092588096-128); assert b'SUNSET' in f.read(128),'GAGAL: data SUNSET'
f.seek(3092588096+24); lapis=f.read(36*4)
f.seek(base[int(r[1])]+int(r[2])*2048); D=f.read(int(r[3]))
C={}
def jalan(s,e):
    while s+8<=e:
        i,l=struct.unpack_from('<II',D,s)
        if s+8+l>e: return
        if i&0x80000000: jalan(s+8,s+8+l)
        elif i: C.setdefault(i,[]).append(D[s+8:s+8+l])
        s+=8+l
jalan(0,len(D))
def H(s):
    v=0xFFFFFFFF
    for c in s.encode(): v=(v*33+c)&0xFFFFFFFF
    return v
N={H('SUNCENTER'):0,H('SUNMAJORRAYS'):1}
T={}
for A,B in zip(C[0x33310004],C[0x33320002]):
    B=B.lstrip(b'\x11')
    for k in range(len(A)//124):
        x=A[124*k:124*k+124]; w=struct.unpack('<31I',x)
        if w[9] not in N: continue
        W,Hh=struct.unpack_from('<HH',x,68); off,sz=w[12],w[14]
        assert (W,Hh)==(128,128),'GAGAL: ukuran'
        hd=b'DDS '+struct.pack('<7I',124,0x81007,Hh,W,sz,0,1)+bytes(44)+struct.pack('<2I4s5I',32,4,b'DXT3',0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)
        a=Image.open(io.BytesIO(hd+B[off:off+sz])).convert('RGBA').split()[3]
        p=Image.new('L',(128,128),255)
        T[N[w[9]]]=Image.merge('RGBA',(p,p,p,a)).tobytes()
assert len(T)==2,'GAGAL: tekstur'
open(os.path.join(sys.argv[1],'matahari.bin'),'wb').write(b'MWMT'+struct.pack('<I',4)+lapis+T[0]+T[1])
print('OK matahari.bin')
