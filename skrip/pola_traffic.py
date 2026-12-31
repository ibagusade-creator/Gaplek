import re,struct
exec(open('skrip/m3cari.py').read().split("print('berkas:'")[0])
name,off,size=found[0]
with open(ISO,'rb') as f: f.seek(off); d=f.read(size)
u=lambda o: struct.unpack_from('<I',d,o)[0]
M=0xffffffff
def mix(a,b,c):
    for x,y,z in ((13,8,13),(12,16,5),(3,10,15)):
        a=((a-b-c)&M)^(c>>x); b=((b-c-a)&M)^((a<<y)&M); c=((c-a-b)&M)^(b>>z)
    return a,b,c
def vlt(k):
    a=b=0x9e3779b9; c=0xabcdef00; i=0
    w=lambda t: int.from_bytes(t,'little')
    while len(k)-i>=12:
        a,b,c=mix((a+w(k[i:i+4]))&M,(b+w(k[i+4:i+8]))&M,(c+w(k[i+8:i+12]))&M); i+=12
    t=k[i:]; c=(c+len(k)+(w(t[8:])<<8))&M
    return mix((a+w(t[:4]))&M,(b+w(t[4:8]))&M,c)[2]
nama={vlt(s):s.decode() for s in re.findall(rb'[A-Za-z0-9_:]{3,}',d)}
B,V=u(0x1c),u(0x20)
P={}
for o in range(0x88768,0x88760+u(0x88764)-15,16):
    at,t,i,dst=struct.unpack_from('<IHHQ',d,o)
    if t==3: P.setdefault(at,[]).append(dst)
for m in re.finditer(struct.pack('<I',vlt(b'Vehicles')),d[0x6c150:0x6c500]):
    p=0x6c150+m.start()
    k=d.rfind(struct.pack('<I',vlt(b'trafficpattern')),0,p)
    print('==',nama.get(u(k-4),hex(u(k-4))))
    ok=0
    for dst in P.get(p+4-V,[]):
        for a in (B+dst,V+dst):
            if a+8>len(d): continue
            cap,n,sz=struct.unpack_from('<HHI',d,a)
            if ok or sz!=24 or not 0<n<=cap<=32: continue
            ok=1
            for e in range(a+8,a+8+24*n,24):
                key,r,x,pc=u(e+4),struct.unpack_from('<f',d,e+12)[0],u(e+16),u(e+20)
                print(' ',nama.get(key,hex(key)),pc,'| %g %d'%(r,x))
    if not ok: print('  tidak terbaca',[hex(x) for x in P.get(p+4-V,[])])
