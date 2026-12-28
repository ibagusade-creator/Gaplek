# pakai: python3 07_laut.py berkas_keluaran (perlu mw_list.txt, mw_idx.csv, penempatan.zip, tiles/tiles.txt di HOME)
import csv,re,struct,zipfile,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','arsip'))
import e10
import numpy as np
E=e10.E
base={int(m.group(1)):int(l.split()[1]) for l in open(E('~/mw_list.txt')) for m in [re.search(r'ZZDATA(\d+)\.BIN',l,re.I)] if m}
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='4b91a993'][0]
f=open(__import__('os').environ.get('ISO','/storage/emulated/0/MostWanted/NFSBLACKp.iso'),'rb')
f.seek((base[int(r[1])]+int(r[2]))*2048);A=f.read(int(r[3]))
Cc=np.array(open(E('~/tiles/tiles.txt')).readline().split()[1:4],float)
blok={};nama=set()
def pecah(t):
    e=[np.hypot(*(t[(i+1)%3,6:8]-t[i,6:8])) for i in range(3)]
    i=int(np.argmax(e))
    if e[i]<=120:
        c=np.floor(t[:,6:8].mean(0)/400).astype(int);blok.setdefault((int(c[0]),int(c[1])),[]).append(t);return
    a,b,c=t[i],t[(i+1)%3],t[(i+2)%3];m=(a+b)/2
    pecah(np.array([a,m,c]));pecah(np.array([m,b,c]))
for x in csv.DictReader(zipfile.ZipFile(E('~/penempatan.zip')).read('models.csv').decode().splitlines()):
    n=x['nama'].upper()
    if n not in ('TRN_OCEAN_A','TRN_OCEAN_B') or n in nama: continue
    nama.add(n);o=int(x['objek'])
    for W,tri,h in e10.model(A[o:o+int(x['panjang'])])[1]:
        col=np.frombuffer(W[:,2].tobytes(),'<u1').reshape(-1,4)
        X=np.c_[W[:,0:2],col,W[:,3:6]].astype(float)
        for t in X[tri]: pecah(t)
assert len(nama)==2,'GAGAL: model laut tidak lengkap'
hd=b'';vs=b'';mulai=0
for (i,j),ts in sorted(blok.items()):
    X=np.concatenate(ts)
    R=np.zeros(len(X),[('uv','<f4',2),('c','u1',4),('p','<f4',3)])
    R['uv']=X[:,:2];R['c']=np.rint(X[:,2:6]);R['p']=(X[:,6:9]-Cc)*0.05
    hd+=struct.pack('<2f2I',((i+0.5)*400-Cc[0])*0.05,((j+0.5)*400-Cc[1])*0.05,mulai,len(X))
    vs+=R.tobytes();mulai+=len(X)
assert 0<mulai<200000,'GAGAL: jumlah titik %d'%mulai
out=struct.pack('<2I',len(blok),mulai)+hd+vs
open(sys.argv[1],'wb').write(out)
print('OK laut segitiga',mulai//3,'byte',len(out))
