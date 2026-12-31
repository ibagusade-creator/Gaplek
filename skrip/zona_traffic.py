import re,struct
kode=open('skrip/m3cari.py').read()
exec(kode.split("found = [")[0])
M=0xffffffff
K={}
for n in 'downtown industrial cityhighway collegehighway collegenorth collegesouth coastalnorth coastalsouth'.split():
    h=M
    for c in n.encode(): h=(h*33+c)&M
    K[struct.pack('<I',h)]=n
sz,lba=[(int(s),int(l)) for s,l,p in lst if p.strip()=='NFS/ZZDATA9.BIN'][0]
with open(ISO,'rb') as f: f.seek(lba*2048); d=f.read(sz)
for m in re.finditer(b'|'.join(re.escape(k) for k in K),d):
    o=m.start()
    if d[o+4:o+16]!=bytes(12): continue
    box=struct.unpack_from('<4f',d,o-16); n,u=struct.unpack_from('<HH',d,o+16)
    if not 2<n<200: print(K[m.group()],'jumlah titik aneh',n); continue
    pt=[struct.unpack_from('<2f',d,o+20+8*i) for i in range(n)]
    xs,ys=zip(*pt)
    cocok=all(abs(a-b)<1 for a,b in zip(box,(min(xs),min(ys),max(xs),max(ys))))
    print(K[m.group()],'titik',n,u,'cocok',cocok,'kotak %.0f %.0f %.0f %.0f'%box)
    print(' ',' '.join('%.1f,%.1f'%p for p in pt))
