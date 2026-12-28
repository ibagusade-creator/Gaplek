import struct,os
E=os.path.expanduser
D=open(E('~/gtpk0.bin'),'rb').read()
def ch(t):
    s=D.find(struct.pack('<I',t));z=struct.unpack_from('<I',D,s+4)[0];return D[s+8:s+8+z]
A=ch(0x33310004);B=ch(0x33320002)
R=[]
for i in range(len(A)//124):
    r=A[124*i:124*i+124];w=struct.unpack('<31I',r)
    R.append((w[12],w[14],r[12:36].split(b'\0')[0].decode('latin1'),r[74],w[9]))
R.sort()
print('len B',len(B),'off min',R[0][0],'akhir',R[-1][0]+R[-1][1])
tot=0
for a,b in zip(R,R[1:]):
    g=b[0]-(a[0]+a[1])
    if g: tot+=g;print('celah',g,'setelah',a[2][:20],'fmt %02x'%a[3],'sz',a[1],'off',a[0])
print('total celah',tot)
