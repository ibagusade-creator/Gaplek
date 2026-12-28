# pakai: python3 09_jalan.py berkas_keluaran (perlu mw_list.txt, mw_idx.csv, penempatan.zip, tiles/tiles.txt, tiles/garis.bin di HOME)
import csv,re,struct,zipfile,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','arsip'))
import numpy as np,e10
E=e10.E
base={int(m.group(1)):int(l.split()[1]) for l in open(E('~/mw_list.txt')) for m in [re.search(r'ZZDATA(\d+)\.BIN',l,re.I)] if m}
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='4b91a993'][0]
f=open(__import__('os').environ.get('ISO','/storage/emulated/0/MostWanted/NFSBLACKp.iso'),'rb')
f.seek((base[int(r[1])]+int(r[2]))*2048);A=f.read(int(r[3]))
Cc=np.array(open(E('~/tiles/tiles.txt')).readline().split()[1:4],float)
SC=0.05
def kids(a,e):
    while a+8<=e:
        i,l=struct.unpack_from('<II',A,a); yield i,a+8,l; a+=8+l
def model_jalan():
    for i,s,l in kids(0,len(A)):
        if i!=0x80134000: continue
        nm=re.findall(rb'Scenery_([A-Za-z0-9_]+)',A[s+16:s+316])
        if not(nm and b'Road' in nm[0]): continue
        for j,s2,l2 in kids(s,s+l):
            if j!=0x80134010: continue
            mn,ps=e10.model(A[s2-8:s2+l2])
            if 'ROAD' not in mn or mn.split('_')[0] in ('SHD','PAN','RFL') or 'TRACKBARRIER' in mn: continue
            yield ps
g=np.fromfile(E('~/tiles/garis.bin'),'<f4',offset=8).reshape(-1,5)
p=g[:,0:2];d=g[:,2:4]-p;dd=np.maximum((d*d).sum(1),1e-12)
J={}
for ps in model_jalan():
    for W,tri,h in ps:
        for c in (W[:,3:6].astype(float)[tri].mean(1)-Cc)*SC:
            k=tuple(np.floor(c/(8*SC)).astype(int))
            if k in J: continue
            n=(np.abs(p-c[:2]).max(1)<40*SC)
            t=np.clip(((c[:2]-p[n])*d[n]).sum(1)/dd[n],0,1)
            if not n.any() or np.linalg.norm(p[n]+t[:,None]*d[n]-c[:2],axis=1).min()>=3*SC: J[k]=c
assert 0<len(J)<=100000,'GAGAL: jumlah titik %d'%len(J)
out=b'MWJL'+struct.pack('<I',len(J))+np.array(list(J.values()),'<f4').tobytes()
open(sys.argv[1],'wb').write(out)
print('OK jalan titik',len(J),'byte',len(out))
