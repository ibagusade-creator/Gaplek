import sys,struct,math,shutil
H='/data/data/com.termux/files/home/'
T='/storage/emulated/0/IDM/PSP/GAME/MWVIEW/tiles/'
P=[tuple(map(float,l.split(' pos ')[1].split()[:3])) for l in open(T+'log.txt') if ' pos ' in l]
M=H+'trotoar_mulai.txt'
if sys.argv[1:]==['mulai']:
    open(M,'w').write(str(len(P))); print('MULAI dari SELECT ke',len(P)); sys.exit()
P=P[int(open(M).read()):]
assert len(P)>=2,'GAGAL: titik baru cuma %d'%len(P)
L=[]
for a,b in zip(P,P[1:]):
    d=math.hypot(b[0]-a[0],b[1]-a[1])
    if d<0.05 or d>3.0: continue
    k=math.ceil(d/0.25)
    for i in range(k):
        u=[a[j]+(b[j]-a[j])*i/k for j in range(3)];v=[a[j]+(b[j]-a[j])*(i+1)/k for j in range(3)]
        L.append(struct.pack('<5f',u[0],u[1],v[0],v[1],(u[2]+v[2])/2))
g=open(T+'garis.bin','rb').read()
n=struct.unpack_from('<I',g,4)[0]
assert L and g[:4]==b'MWGR' and len(g)==8+20*n and n+len(L)<=12000,'GAGAL: garis %d + %d'%(n,len(L))
shutil.copy(T+'garis.bin',H+'garis.bin.bak')
shutil.copy(H+'pagar_jalan.bin',H+'pagar_jalan.bin.bak')
open(T+'garis.bin','wb').write(b'MWGR'+struct.pack('<I',n+len(L))+g[8:]+b''.join(L))
open(H+'pagar_jalan.bin','ab').write(b''.join(L))
baru=len(P)+int(open(M).read())
open(M,'w').write(str(baru))
print('OK: titik',len(P),'garis baru',len(L))
