import os,sys
E=os.path.expanduser
BLOK=r'''
import zipfile
CAP=30000
URUT={'TRN':0,'XB':1,'XW':2,'XT':3,'XS':4,'XO':5}
Z=zipfile.ZipFile(E('~/penempatan.zip'));A=Z.read('sections.bin')
M={};jalan=set();rc={p for p,l in CPS}
for x in csv.DictReader(Z.read('models.csv').decode().splitlines()):
    h=int(x['hash'],16);M[h]=(x['nama'],int(x['objek']),int(x['panjang']))
    if int(x['kontainer']) in rc: jalan.add(h)
isi=collections.Counter()
for W,tri in parts:
    c=W[tri,5:7].mean(1);u,n=np.unique(np.floor(c/T).astype(int),axis=0,return_counts=True)
    for k,v in zip(u,n): isi[(int(k[0]),int(k[1]))]+=int(v)
p=0;seen=set();cand=[]
while p<len(A):
    d=[]
    for k in range(4):
        l=struct.unpack_from('<I',A,p)[0];d.append(A[p+4:p+4+l]);p+=4+l
    O=d[1][len(d[1])%72:];I=d[2][len(d[2])%64:]
    for q in range(0,len(I),64):
        t=I[q:q+64];k=struct.unpack_from('<H',t,62)[0]
        hs=struct.unpack_from('<3I',O,72*k+28)
        if hs[0] not in M or hs[0] in jalan: continue
        kat=M[hs[0]][0].split('_')[0]
        if kat not in URUT: continue
        bb=struct.unpack_from('<6f',t);key=(hs[0],t[:24],t[32:44])
        dim=max(bb[3]-bb[0],bb[4]-bb[1],bb[5]-bb[2])
        if key in seen or (kat=='XO' and dim<6): continue
        seen.add(key)
        h=next(x for x in (hs[2],hs[1],hs[0]) if x in M)
        tk=(int((bb[0]+bb[3])/2//T),int((bb[1]+bb[4])/2//T))
        cand.append((URUT[kat],-dim,len(cand),tk,h,t[32:62],kat))
cand.sort()
print('kandidat',len(cand),flush=True)
cache={}
def model(h):
    if h in cache: return cache[h]
    nm,off,ln=M[h];f.seek(o+off);D=f.read(ln);out=[]
    for j,s2,l2 in kids(D,8,len(D)):
        if j!=0x80134100: continue
        b02=b03=None;b01=[]
        for tp,s3,l3 in kids(D,s2,s2+l2):
            if tp==0x134b02: b02=D[s3:s3+l3]
            elif tp==0x134b03: b03=D[s3:s3+l3]
            elif tp==0x134b01: b01.append(D[s3:s3+l3])
        if not(b02 and b03): continue
        pd=len(b02)%96;N=(len(b02)-pd)//96
        cn=[struct.unpack_from('<I',b02,pd+96*n+32)[0]&0xFFFF for n in range(N)]
        if 2*sum(cn)>len(b03): continue
        zz=len(b03)-len(b03.lstrip(b'\x11'));ix=np.frombuffer(b03[zz:zz+2*sum(cn)],'<u2').astype(np.int64);off2=0
        for n in range(min(N,len(b01))):
            c=cn[n];part=ix[off2:off2+c];off2+=c
            if c%3 or c==0 or len(part)!=c: continue
            r_=load(b01[n],part)
            if r_ is None: continue
            st,a=r_;W=np.empty((len(a),8),np.float32)
            W[:,0:2]=a[:,4:6];W[:,3:5]=0;W[:,5:8]=a[:,0:3]
            W[:,2]=(np.frombuffer(a[:,3].tobytes(),'<u4')|np.uint32(0xff000000)).view(np.float32)
            out.append((W,part.reshape(-1,3)))
    cache[h]=out;return out
ok=collections.Counter();buang=collections.Counter()
for n,(pr,_,__,tk,h,raw,kat) in enumerate(cand):
    if n%5000==0: print('objek',n,'/',len(cand),flush=True)
    ps=model(h);nt=sum(len(t) for _,t in ps)
    if isi[tk]+nt>CAP: buang[kat]+=1;continue
    isi[tk]+=nt;ok[kat]+=1
    pv=np.array(struct.unpack_from('<3f',raw,0),np.float32)
    m=np.array(struct.unpack_from('<9h',raw,12),np.float32).reshape(3,3)/8192
    for W,tri in ps:
        V=W.copy();V[:,5:8]=W[:,5:8]@m+pv;parts.append((V,tri))
print('dipasang',dict(ok));print('dibuang (tile penuh)',dict(buang))
'''
if __name__=='__main__':
    s=open(E('~/e6.py')).read();k="\nprint('bagian'"
    if s.count(k)!=1: sys.exit('GAGAL: titik sisip %d kali'%s.count(k))
    exec(compile(s.replace(k,BLOK+k),'e8',"exec"),{'__name__':'e8'})
