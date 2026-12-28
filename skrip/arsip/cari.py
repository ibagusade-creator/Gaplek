import csv,re,struct,zipfile,math
import numpy as np
from e10 import E,kids,model,URUT,BENDA
H='/storage/emulated/0/IDM/PSP/GAME/MWVIEW/tiles/'
p=[l.split() for l in open(H+'log.txt') if ' pos ' in l][-1];i=p.index('pos')
cx,cy,ang=float(p[i+1]),float(p[i+2]),float(p[i+4])
h=open(H+'tiles.txt').readline().split();Cc=np.array([float(v) for v in h[1:4]]);SC=float(h[5])
pos=np.array([cx/SC+Cc[0],cy/SC+Cc[1]]);f=np.array([math.sin(ang),math.cos(ang)]);r=np.array([f[1],-f[0]])
def cek(nama,P):
    n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);l=np.linalg.norm(n,axis=1)
    Q=P[(l>1e-6)&(np.abs(n[:,2])<=0.5*l)]
    d=(Q[:,:,:2]-pos)@f;s=(Q[:,:,:2]-pos)@r
    m=(d.max(1)>=0)&(d.min(1)<=4)&(s.max(1)>=-0.9)&(s.min(1)<=0.9)
    if m.any():
        z=Q[m][:,:,2]-Cc[2];print(nama,'tri',int(m.sum()),'z %.1f..%.1f'%(z.min(),z.max()))
base={}
for l in open(E('~/mw_list.txt')):
    g=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if g: base[int(g.group(1))]=int(l.split()[1])
x0=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='4b91a993'][0]
iso=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
iso.seek((base[int(x0[1])]+int(x0[2]))*2048);A=iso.read(int(x0[3]))
Z=zipfile.ZipFile(E('~/penempatan.zip'));sec=Z.read('sections.bin')
rc=set()
for i,s,l in kids(A,0,len(A)):
    if i!=0x80134000: continue
    nm=re.findall(rb'Scenery_([A-Za-z0-9_]+)',A[s+16:s+316])
    if not(nm and b'Road' in nm[0]): continue
    rc.add(s-8)
    for j,s2,l2 in kids(A,s,s+l):
        if j!=0x80134010: continue
        mn,ps=model(A[s2-8:s2+l2])
        if mn.split('_')[0] in ('SHD','PAN','RFL') or 'TRACKBARRIER' in mn: continue
        for W,tri,th in ps: cek('JALAN '+mn,W[tri,3:6].astype(float))
M={};jalan=set()
for x in csv.DictReader(Z.read('models.csv').decode().splitlines()):
    k=int(x['hash'],16);M[k]=(x['nama'],int(x['objek']),int(x['panjang']))
    if int(x['kontainer']) in rc: jalan.add(k)
q0=0;seen=set();cache={}
while q0<len(sec):
    d=[]
    for k in range(4):
        l=struct.unpack_from('<I',sec,q0)[0];d.append(sec[q0+4:q0+4+l]);q0+=4+l
    O=d[1][len(d[1])%72:];I=d[2][len(d[2])%64:]
    for q in range(0,len(I),64):
        t=I[q:q+64];k=struct.unpack_from('<H',t,62)[0]
        hs=struct.unpack_from('<3I',O,72*k+28)
        if hs[0] not in M or hs[0] in jalan: continue
        nama=M[hs[0]][0];kat=nama.split('_')[0]
        if kat not in URUT or 'TRACKBARRIER' in nama or re.search(BENDA,nama): continue
        bb=struct.unpack_from('<6f',t)
        if not(bb[0]-5<=pos[0]<=bb[3]+5 and bb[1]-5<=pos[1]<=bb[4]+5): continue
        key=(hs[0],t[:24],t[32:44])
        if key in seen or (kat=='XO' and max(bb[3]-bb[0],bb[4]-bb[1],bb[5]-bb[2])<6): continue
        seen.add(key)
        g=next(v for v in (hs[2],hs[1],hs[0]) if v in M)
        if g not in cache:
            off,ln=M[g][1:];cache[g]=model(A[off:off+ln])[1]
        pv=np.array(struct.unpack_from('<3f',t,32));mt=np.array(struct.unpack_from('<9h',t,44)).reshape(3,3)/8192
        for W,tri,th in cache[g]: cek(nama,(W[:,3:6]@mt+pv)[tri])
print('selesai')
