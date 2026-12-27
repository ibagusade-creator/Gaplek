import glob,math,numpy as np
H='/data/data/com.termux/files/home/'
for f in glob.glob(H+'tiles/*'):
    b=open(f,'rb').read(200)
    if b[:2]==b'C ': C=[float(v) for v in b.split()[1:4]];break
o0=np.array([p/0.05+c for p,c in zip((-51.259,108.092,3.410),C)])
d=np.array([math.sin(3.67),math.cos(3.67),0.0]);sisi=np.array([d[1],-d[0],0.0])
class Stop(Exception): pass
s=open(H+'e10.py').read()
ganti=[('@m+pv;pasang(V,tri,th)','@m+pv;_n=len(parts);pasang(V,tri,th);NAMA.update({id(q):M[h][0] for q in parts[_n:]})'),
       ('fp=np.array(','HIT.extend(parts);raise Stop\n    fp=np.array(')]
assert all(s.count(a)==1 for a,b in ganti),'titik sisip tidak pas'
for a,b in ganti: s=s.replace(a,b)
g={'__name__':'__main__','__file__':H+'e10.py','HIT':[],'NAMA':{},'Stop':Stop}
try: exec(compile(s,'e10','exec'),g)
except Stop: pass
R={}
for q in g['HIT']:
    W,tri,th=q;T=W[:,3:6][np.asarray(tri).reshape(-1,3)].astype(float)
    T=T[(T.min(1)[:,:2]<o0[:2]+40).all(1)&(T.max(1)[:,:2]>o0[:2]-40).all(1)]
    if not len(T): continue
    v0=T[:,0];e1=T[:,1]-v0;e2=T[:,2]-v0;n=np.cross(e1,e2)
    tegak=np.abs(n[:,2])<0.5*np.linalg.norm(n,axis=1)
    P=np.cross(d,e2);det=(e1*P).sum(1)
    for dz in (-1,0,0.5,1,2):
        for k in (-1,0,1):
            tv=o0+[0,0,dz]+k*sisi-v0;Q=np.cross(tv,e1)
            with np.errstate(all='ignore'):
                u=(tv*P).sum(1)/det;w=(Q@d)/det;t=(e2*Q).sum(1)/det
                ok=tegak&(np.abs(det)>1e-9)&(u>=0)&(w>=0)&(u+w<=1)&(t>0)&(t<40)
            for i in np.where(ok)[0]:
                key=(g['NAMA'].get(id(q),'KONTAINER JALAN'),str(th))
                if key not in R or t[i]<R[key][0]: R[key]=(t[i],T[i,:,2].min()-o0[2],T[i,:,2].max()-o0[2])
print('kena %d'%len(R))
for (nm,th),(j,a,b) in sorted(R.items(),key=lambda r:r[1][0])[:15]: print('jarak %.1f %s tex %s tinggi %+.1f..%+.1f'%(j,nm,th,a,b))
