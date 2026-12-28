import csv,re,struct,os,collections
E=os.path.expanduser
def walk(A,s,e):
    while s+8<=e:
        i,l=struct.unpack_from('<II',A,s)
        if s+8+l>e: break
        if i: yield i,s+8,l
        s+=8+l
def psp(d,f):
    o=bytearray();n=8 if f==34 else 16
    for q in range(0,len(d),n):
        b=d[q:q+n];c=b[-8:]
        o+=c[4:]+c[:4]
        if n==16: o+=b[:8]
    return bytes(o)
def olah(A):
    pakai=set();T={}
    def geo(s,e):
        for i,s2,l in walk(A,s,e):
            if i==0x134012:
                for q in range(s2+l%8,s2+l,8): pakai.add(struct.unpack_from('<I',A,q)[0])
            elif i&0x80000000: geo(s2,s2+l)
    def pack(s,e):
        C={}
        def cari(s,e):
            for i,s2,l in walk(A,s,e):
                C[i]=(s2,l)
                if i&0x80000000: cari(s2,s2+l)
        cari(s,e)
        s4,l4=C[0x33310004];d,dl=C[0x33320002]
        pad=120 if A[d:d+120]==b'\x11'*120 else len(A[d:d+256])-len(A[d:d+256].lstrip(b'\x11'))
        for q in range(s4+l4%124,s4+l4,124):
            r=A[q:q+124];h=struct.unpack_from('<I',r,36)[0]
            off,sz=struct.unpack_from('<I',r,48)[0],struct.unpack_from('<I',r,56)[0]
            w,ht=struct.unpack_from('<2H',r,68);f=r[74]
            if f not in(34,36) or h in T: continue
            a=d+pad+off;end=a+sz
            size=lambda w,h:((w+3)//4)*((h+3)//4)*(8 if f==34 else 16)
            while max(w,ht)>128 and a+size(w,ht)+size(max(w//2,1),max(ht//2,1))<=end:
                a+=size(w,ht);w=max(w//2,1);ht=max(ht//2,1)
            T[h]=(w,ht,f,A[a:a+size(w,ht)],r[12:36].split(b'\0')[0],1 if r[85]==1 or r[86]==1 else 0)
    for i,s,l in walk(A,0,len(A)):
        if i==0x80134000: geo(s,s+l)
        elif i==0xb3300000: pack(s,s+l)
    return pakai,T
def tulis(path,pakai,T):
    ids=[h for h in sorted(T) if (pakai is None or h in pakai) and not T[h][4].startswith(b'SHD_')]
    with open(path,'wb') as o:
        o.write(b'MWTC'+struct.pack('<I',len(ids)))
        for h in ids:
            w,ht,f,d,_,m=T[h];b=psp(d,f)
            o.write(struct.pack('<I2H2I',h,w,ht,f|m<<8,len(b))+b)
    c=collections.Counter(max(T[h][0],T[h][1]) for h in ids)
    print('tekstur',len(ids),'ukuran MB %.1f'%(os.path.getsize(path)/1e6),'sisi terbesar',dict(sorted(c.items())))
if __name__=='__main__':
    base={}
    for l in open(E('~/mw_list.txt')):
        m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
        if m: base[int(m.group(1))]=int(l.split()[1])
    r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='4b91a993'][0]
    f=open(__import__('os').environ.get('ISO','/storage/emulated/0/MostWanted/NFSBLACKp.iso'),'rb')
    f.seek((base[int(r[1])]+int(r[2]))*2048)
    tulis(E('~/texkota.bin'),*olah(f.read(int(r[3]))))
