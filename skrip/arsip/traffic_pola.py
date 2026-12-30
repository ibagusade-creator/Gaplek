import mmap,struct,re
def h(k):
    M=0xffffffff;a=b=0x9e3779b9;c=0xabcdef00
    def mix(a,b,c):
        for x,y,z in ((13,8,13),(12,16,5),(3,10,15)):
            a=(a-b-c)&M;a^=c>>x
            b=(b-c-a)&M;b^=(a<<y)&M
            c=(c-a-b)&M;c^=b>>z
        return a,b,c
    i=0;n=len(k)
    while n-i>=12:
        u,v,w=struct.unpack_from('<3I',k,i);a,b,c=mix((a+u)&M,(b+v)&M,(c+w)&M);i+=12
    t=k[i:]+bytes(12)
    a=(a+int.from_bytes(t[0:4],'little'))&M
    b=(b+int.from_bytes(t[4:8],'little'))&M
    c=(c+n+(int.from_bytes(t[8:11],'little')<<8))&M
    return mix(a,b,c)[2]
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
m=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
N={}
for x in re.finditer(rb'[A-Za-z_][A-Za-z0-9_]{2,40}',m[0xad800000:0xada00000]):
    for s in (x.group(),x.group().lower()): N[h(s)]=s.decode()
for s in 'pvehicle trafficpattern Vehicles Vehicle Rate Weight SpawnRate Percent Count CollectionName MaxInstances'.split(): N[h(s.encode())]=s

BIN,VLT,PT=0xad848400,0xad89d880,0xad8d0ae0
W=lambda o:struct.unpack_from('<I',m,o)[0]
o,akhir,cur,P=PT+8,PT+W(PT+4),None,{}
while o+12<=akhir:
    off,t,i,d=struct.unpack_from('<IHHI',m,o);o+=12
    if t==0: break
    if t==2: cur=i
    elif t==3 and cur==0: P[VLT+off]=(i,d)
print('penunjuk di rekaman:',len(P))
nama='default collegehighway coastalnorth industrial collegenorth cityhighway collegesouth downtown coastalsouth drag'.split()
H={h(s.encode()):s for s in nama}
for a in range(0xad8b4400,0xad8b4780,4):
    if W(a)!=h(b'Vehicles') or a+4 not in P: continue
    i,d=P[a+4];t=BIN+d
    w=next((H[W(b)] for b in range(a,a-0x60,-4) if W(b) in H and W(b+4)==h(b'trafficpattern')),'?')
    n=struct.unpack_from('<H',m,t)[0]
    print('==',w,'dep',i,hex(t),'jumlah',n)
    for k in range(min(n,12)):
        e=t+8+k*24
        x=struct.unpack_from('<fII',m,e+12)
        print('  ',N.get(W(e+4),hex(W(e+4))),x)
