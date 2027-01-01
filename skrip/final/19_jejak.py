# pakai: python3 -B 19_jejak.py folder_hasil -> glow02.bin (32 byte, baris tengah FX_GLOW02 dari ISO)
import os,sys,struct
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','jd.py')).read().split('h=sys.argv[1]')[0])
r=R['5aa35c92'];f.seek((base[int(r[1])]+int(r[2]))*2048);D=f.read(int(r[3]))
if D[:4]==b'JDLZ': D=jdlz(D)
L=[]
def jalan(s,e,d=0):
    while s+8<=e:
        i,l=struct.unpack_from('<II',D,s);b=s+8
        if l>e-b: return
        if i in (0x33310004,0x33320002): L.append((i,b,l))
        if i&0x80000000 and d<8: jalan(b,b+l,d+1)
        s=b+l
jalan(0,len(D))
info=None
for i,b,l in L:
    if i==0x33310004:
        p=D.find(struct.pack('<I',0x85817260),b,b+l)
        if p>=0: info=D[b+(p-b)//124*124:][:124]
    elif info: break
s=b
while D[s]==0x11: s+=1
s+=struct.unpack_from('<I',info,48)[0]
out=bytearray()
for x in range(32):
    c0,c1,ix=struct.unpack_from('<HHI',D,s+(32+x//4)*16+8)
    p=((c0>>5)&63)*255//63;q=((c1>>5)&63)*255//63
    out.append([p,q,(2*p+q)//3,(p+2*q)//3][(ix>>2*(x%4))&3])
open(os.path.join(sys.argv[1],'glow02.bin'),'wb').write(out)
print('OK glow02',max(out),out[0],out[16])
