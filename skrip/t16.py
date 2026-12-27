import struct,os,numpy as np
E=os.path.expanduser
D=open(E('~/gtpk0.bin'),'rb').read()
def ch(t):
    s=D.find(struct.pack('<I',t));z=struct.unpack_from('<I',D,s+4)[0];return D[s+8:s+8+z]
A=ch(0x33310004);B=ch(0x33320002)
bm={'721aff7c','cc772afb','4c95c6f8','bd1f0e0a','d195be56'}
sc=lambda a:(np.abs(np.diff(a,axis=0)).mean()+np.abs(np.diff(a,axis=1)).mean())/2
def mort(a,b,k):
    i=np.zeros_like(a)
    for j in range(k): i|=((a>>j)&1)<<(2*j)|((b>>j)&1)<<(2*j+1)
    return i
for n in range(len(A)//124):
    r=A[124*n:124*n+124];w=struct.unpack('<31I',r);h='%08x'%w[9]
    if h not in bm: continue
    W,H=struct.unpack_from('<HH',r,68);px=np.frombuffer(B[w[12]:w[12]+W*H],np.uint8)
    pal=np.frombuffer(B[w[13]:w[13]+1024],np.uint8).reshape(256,4).astype(int)
    sw=np.array([(k&~0x18)|((k&8)<<1)|((k&16)>>1) for k in range(256)])
    res=[]
    for pn,L in (('p0',pal[:,2]*3+pal[:,1]*6+pal[:,0]),('clut',(pal[:,2]*3+pal[:,1]*6+pal[:,0])[sw])):
        def add(name,idx):
            res.append((sc(L[px[idx]].astype(float)),pn,name))
        yy,xx=np.mgrid[0:H,0:W]
        add('linear',yy*W+xx)
        k=min(W,H).bit_length()-1;hi=(xx>>k) if W>H else (yy>>k)
        add('morton-x',mort(xx,yy,k)|(hi<<(2*k)));add('morton-y',mort(yy,xx,k)|(hi<<(2*k)))
        for T in (2,4,8,16,32):
            if W%T==0 and H%T==0:
                t=((yy//T)*(W//T)+(xx//T))*T*T
                add('tile%d-baris'%T,t+(yy%T)*T+(xx%T));add('tile%d-kolom'%T,t+(xx%T)*T+(yy%T))
        for W2 in (W//2,W*2):
            H2=W*H//W2;y2,x2=np.mgrid[0:H2,0:W2];add('stride%d'%W2,y2*W2+x2)
    rng=np.random.default_rng(1);rp=px[rng.permutation(len(px))]
    L0=(pal[:,2]*3+pal[:,1]*6+pal[:,0]).astype(float)
    print(h,W,H,'acak %.1f'%sc(L0[rp].reshape(H,W)))
    for s,pn,nm in sorted(res)[:4]: print('  %.1f'%s,pn,nm)
