import glob,math,numpy as np
H='/data/data/com.termux/files/home/'
for f in glob.glob(H+'tiles/*'):
    b=open(f,'rb').read(200)
    if b[:2]==b'C ': C=[float(v) for v in b.split()[1:4]];break
o0=np.array([p/0.05+c for p,c in zip((-51.259,108.092,3.410),C)])
d=np.array([math.sin(3.67),math.cos(3.67),0.0]);sisi=np.array([d[1],-d[0],0.0])
class Stop(Exception): pass
s=open(H+'e10.py').read()
ganti=[('ps=cache[h];nt=',"HIT.append((raw,M,A,model)) if M[h][0].startswith('XB_CAMPUSINT_JG') else None\n        ps=cache[h];nt="),
       ('fp=np.array(','raise Stop\n    fp=np.array(')]
assert all(s.count(a)==1 for a,b in ganti),'titik sisip tidak pas'
for a,b in ganti: s=s.replace(a,b)
g={'__name__':'__main__','__file__':H+'e10.py','HIT':[],'NAMA':{},'Stop':Stop}
try: exec(compile(s,'e10','exec'),g)
except Stop: pass
import struct
R={}
for raw,M,A,model in g['HIT']:
    pv=np.array(struct.unpack_from('<3f',raw,0));m=np.array(struct.unpack_from('<9h',raw,12),float).reshape(3,3)/8192
    for nm,off,ln in [v for v in M.values() if v[0].startswith('XB_CAMPUSINT_JG')]:
        T=np.concatenate([(W[:,3:6]@m+pv)[np.asarray(tri).reshape(-1,3)] for W,tri,_ in model(A[off:off+ln])[1]])
        v0=T[:,0];e1=T[:,1]-v0;e2=T[:,2]-v0;n=np.cross(e1,e2)
        tegak=np.abs(n[:,2])<0.5*np.linalg.norm(n,axis=1)
        P=np.cross(d,e2);det=(e1*P).sum(1);j=99.0
        for dz in (-1,0,0.5,1,2):
            for k in (-1,0,1):
                tv=o0+[0,0,dz]+k*sisi-v0;Q=np.cross(tv,e1)
                with np.errstate(all='ignore'):
                    u=(tv*P).sum(1)/det;w=(Q@d)/det;t=(e2*Q).sum(1)/det
                    ok=tegak&(np.abs(det)>1e-9)&(u>=0)&(w>=0)&(u+w<=1)&(t>0)&(t<40)
                if ok.any(): j=min(j,t[ok].min())
        old=R.get(nm,(99.0,0));R[nm]=(min(j,old[0]),len(T))
for nm,(j,n) in sorted(R.items()): print('%s: %s, %d segitiga'%(nm,'KENA %.1f m'%j if j<99 else 'TEMBUS',n))
