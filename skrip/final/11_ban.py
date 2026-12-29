# pakai: python3 11_ban.py folder_hasil -> ban.bin (SKID_ROAD + TIRESPEW asli)
import os,re,struct,io,sys
from PIL import Image
h=os.path.expanduser('~/')
base={}
for l in open(h+'mw_list.txt'):
    m=re.match(r'(\d+) (\d+) NFS/ZZDATA(\d+)\.BIN',l)
    if m: base[int(m[3])]=int(m[2])*2048
r=next(x for x in (l.strip().split(',') for l in open(h+'mw_idx.csv')) if x[0]=='5a914411')
f=open(os.environ.get('ISO','/storage/emulated/0/MostWanted/NFSBLACKp.iso'),'rb')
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
def idx(x,y,L,T):
    r=s=0; b=1
    while b<L or b<T:
        if b<L: r|=((x&b)!=0)<<s; s+=1
        if b<T: r|=((y&b)!=0)<<s; s+=1
        b<<=1
    return r
T={}
for A,B in zip(C[0x33310004],C[0x33320002]):
    B=B.lstrip(b'\x11')
    for k in range(len(A)//124):
        x=A[124*k:124*k+124]; n=x[12:36].split(b'\0')[0]; w=struct.unpack('<31I',x)
        if n==b'SKID_ROAD':
            d=B[w[12]:w[12]+2048]; p=B[w[13]:w[13]+1024]; o=bytearray()
            for j in range(32):
                for i in range(64):
                    c=d[idx(i,j,64,32)]*4
                    o+=bytes((p[c+2],p[c+1],p[c],min(255,p[c+3]*2)))
            T[n]=bytes(o)
        if n==b'TIRESPEW':
            sz=w[14]
            hd=b'DDS '+struct.pack('<7I',124,0x81007,32,32,sz,0,1)+bytes(44)+struct.pack('<2I4s5I',32,4,b'DXT3',0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)
            g=Image.open(io.BytesIO(hd+B[w[12]:w[12]+sz])).convert('RGBA')
            a=g.split()[3].point(lambda v:min(255,v*2))
            c=g.convert('L').point(lambda v:min(255,v*2))
            T[n]=Image.merge('RGBA',(c,c,c,a)).tobytes()
assert len(T)==2,'GAGAL: tekstur'
open(os.path.join(sys.argv[1],'ban.bin'),'wb').write(b'MWBN'+T[b'SKID_ROAD']+T[b'TIRESPEW'])
print('OK ban.bin')
