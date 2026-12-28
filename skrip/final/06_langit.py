import re,struct,os,sys
import numpy as np
HOME=os.path.expanduser('~/')
ISO=__import__('os').environ.get('ISO','/storage/emulated/0/MostWanted/NFSBLACKp.iso')
ACUAN='/storage/emulated/0/Gapleknfs/langit.bin.cadangan'
def jdlz(d):
    n=struct.unpack_from('<I',d,8)[0];o=bytearray();p=16;f1=f2=1
    while len(o)<n and p<len(d):
        if f1==1: f1=d[p]|0x100;p+=1
        if f2==1: f2=d[p]|0x100;p+=1
        if f1&1:
            if f2&1: L=(d[p+1]|((d[p]&0xF0)<<4))+3;t=(d[p]&15)+1
            else: t=(d[p+1]|((d[p]&0xE0)<<3))+17;L=(d[p]&31)+3
            p+=2
            for _ in range(L): o.append(o[-t])
            f2>>=1
        else: o.append(d[p]);p+=1
        f1>>=1
    return bytes(o[:n])
def huff(d):
    d=d[16:]; st=[0,0,0]
    def get(n):
        while st[1]<n:
            st[0]=(st[0]<<8)|(d[st[2]] if st[2]<len(d) else 0); st[1]+=8; st[2]+=1
        st[1]-=n; v=st[0]>>st[1]; st[0]&=(1<<st[1])-1; return v
    def num():
        if get(1): return get(2)
        n=3
        while not get(1): n+=1
        return get(n)+(1<<n)-4
    assert get(16)==0x30fb,'GAGAL: tipe HUFF'
    ulen=get(24); clue=get(8)
    counts=[0]; base=0
    while True:
        base<<=1; c=num(); counts.append(c); base+=c
        if c and not (base<<(17-len(counts)))&0xffff: break
    used=[0]*256; code=[]; nx=255
    for i in range(sum(counts)):
        k=num()+1
        while k:
            nx=(nx+1)&255
            if not used[nx]: k-=1
        used[nx]=1; code.append(nx)
    tab={}; c=0; i=0
    for L in range(1,len(counts)):
        c<<=1
        for _ in range(counts[L]): tab[(L,c)]=code[i]; c+=1; i+=1
    out=bytearray()
    while True:
        c=0; L=0
        while (L,c) not in tab:
            c=(c<<1)|get(1); L+=1; assert L<=16,'GAGAL: kode HUFF'
        s=tab[(L,c)]
        if s!=clue: out.append(s)
        else:
            r=num()
            if r: out+=bytes([out[-1]])*r
            elif get(1): break
            else: out.append(get(8))
        assert len(out)<=ulen,'GAGAL: keluaran HUFF'
    assert len(out)==ulen,'GAGAL: ukuran HUFF'
    return bytes(out)
def morton(w,h):
    out=np.zeros((h,w),np.int64)
    for y in range(h):
        for x in range(w):
            r=b=0;m=1
            while m<w or m<h:
                if m<w: r|=((x//m)&1)<<b;b+=1
                if m<h: r|=((y//m)&1)<<b;b+=1
                m<<=1
            out[y,x]=r
    return out.ravel()
def tekstur(u,w,h,nama):
    assert nama.encode()[:23] in u[-212:],'GAGAL: nama '+nama
    N=w*h
    pix=np.frombuffer(u,np.uint8,N)[morton(w,h)]
    pal=np.frombuffer(u,np.uint8,1024,N).reshape(256,4)[:,[2,1,0,3]]
    return pal.tobytes(),pix.tobytes()
def main(out):
    base={}
    for l in open(HOME+'mw_list.txt'):
        m=re.match(r'(\d+) (\d+) NFS/ZZDATA(\d+)\.BIN',l)
        if m: base[int(m[3])]=int(m[2])*2048
    R={x[0]:x for x in (l.strip().split(',') for l in open(HOME+'mw_idx.csv'))}
    f=open(ISO,'rb')
    def baca(k):
        r=R[k]; f.seek(base[int(r[1])]+int(r[2])*2048); return f.read(int(r[3]))
    D=baca('05592894'); s=595416
    assert struct.unpack_from('<I',D,s)[0]==0x80134010,'GAGAL: objek SKYDOME'
    C={}
    def jalan(a,e):
        while a+8<=e:
            i,l=struct.unpack_from('<II',D,a)
            if i&0x80000000: jalan(a+8,a+8+l)
            else: C.setdefault(i,[]).append(D[a+8:a+8+l].lstrip(b'\x11'))
            a+=8+l
    jalan(s+8,s+8+struct.unpack_from('<I',D,s+4)[0])
    V=C[0x134b01]; I=C[0x134b03][0]
    assert [len(v)//24 for v in V]==[33,102] and len(I)>=1056,'GAGAL: ukuran kubah'
    V=[b''.join(v[k+16:k+24]+v[k+12:k+16]+v[k:k+12] for k in range(0,len(v),24)) for v in V]
    idx=[I[:288],I[288:1056]]
    T=baca('29ee288f')
    lapis=[(256,256,jdlz(T[1056768:1100416]),'SKY_MIDDAY_A_CAP_A'),
           (512,256,huff(T[1150848:1150848+84050]),'SKY_MIDDAY_A_CLOUDS_A')]
    hasil=[b'MWSK']
    for i,(w,h,u,nama) in enumerate(lapis):
        pal,pix=tekstur(u,w,h,nama)
        hasil+=[struct.pack('<4I',len(V[i])//24,len(idx[i])//2,w,h),pal,pix,V[i],idx[i]]
    B=b''.join(hasil); open(out,'wb').write(B)
    print('ukuran',len(B))
    if os.path.exists(ACUAN):
        A=open(ACUAN,'rb').read(); beda=sum(a!=b for a,b in zip(A,B))
        print('sama persis',A==B,'byte beda',beda)
main(sys.argv[1])
