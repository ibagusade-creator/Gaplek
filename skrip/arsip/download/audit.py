import sys,os,csv,re,struct,collections
H='/data/data/com.termux/files/home';sys.path.insert(0,H)
import numpy as np, t2, e10
base={int(m.group(1)):int(l.split()[1]) for l in open(H+'/mw_list.txt') for m in [re.search(r'ZZDATA(\d+)\.BIN',l,re.I)] if m}
r=[x for x in csv.reader(open(H+'/mw_idx.csv')) if x[0]=='4b91a993'][0]
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
f.seek((base[int(r[1])]+int(r[2]))*2048);A=f.read(int(r[3]))

# 1. tekstur
pakai,T=t2.olah(A)
fmt={}
def cari(s,e,C):
    for i,s2,l in t2.walk(A,s,e):
        C[i]=(s2,l)
        if i&0x80000000: cari(s2,s2+l,C)
for i,s,l in t2.walk(A,0,len(A)):
    if i==0xb3300000:
        C={};cari(s,s+l,C);s4,l4=C[0x33310004]
        for q in range(s4+l4%124,s4+l4,124):
            fmt.setdefault(struct.unpack_from('<I',A,q+36)[0],A[q+74])
hilang=pakai-set(T)
print('TEKSTUR dipakai',len(pakai),'terbaca',len(pakai&set(T)),'tidak terbaca',len(hilang))
print('tidak terbaca per format',dict(collections.Counter(fmt.get(h,'tidak ada di berkas') for h in hilang)))

# 2. bentuk titik (stride)
def coba(vb,mx,st):
    z=len(vb)-len(vb.lstrip(b'\x11'))
    pp=next((q for q in range(z,-1,-1) if (len(vb)-q)%st==0),None)
    if pp is None: return None
    nv=(len(vb)-pp)//st
    if nv==0 or mx>=nv: return None
    a=np.frombuffer(vb[pp:pp+nv*st],'<f4').reshape(nv,st//4)
    return a if np.all(np.abs(a[:,:3])<20000) else None
def rusak(a):
    uv=a[:,4:6]
    return not np.all(np.isfinite(uv)) or bool(np.any(np.abs(uv)>100))
S=collections.Counter();buruk=[]
def load(vb,mx):
    a=coba(vb,mx,36);b=coba(vb,mx,24)
    S['potongan']+=1
    S['cocok 36 saja' if a is not None and b is None else 'cocok 24 saja' if b is not None and a is None else 'DUA-DUANYA cocok' if a is not None else 'TIDAK cocok']+=1
    p=a if a is not None else b
    if p is not None and rusak(p):
        S['UV rusak']+=1;buruk.append(1)
        if a is not None and b is not None and not rusak(b): S['UV rusak tapi 24 waras']+=1
    return p
e10.load=load
nama=collections.Counter()
for i,s,l in e10.kids(A,0,len(A)):
    if i!=0x80134000: continue
    for j,s2,l2 in e10.kids(A,s,s+l):
        if j!=0x80134010: continue
        n0=len(buruk);mn=e10.model(A[s2-8:s2+l2])[0]
        if len(buruk)>n0 and not mn.startswith('SHD'): nama[mn]+=len(buruk)-n0
print('TITIK',dict(S))
print('MODEL UV rusak',len(nama))
for n,c in nama.most_common(10): print(' ',n,c)
