import glob,math
H='/data/data/com.termux/files/home/'
for f in glob.glob(H+'tiles/*'):
    b=open(f,'rb').read(200)
    if b[:2]==b'C ': C=[float(x) for x in b.split()[1:4]];break
else: raise SystemExit('berkas indeks tiles tidak ketemu')
x,y,z=[p/0.05+c for p,c in zip((-51.259,108.092,3.410),C)]
d=(math.sin(3.67),math.cos(3.67))
class Stop(Exception): pass
s=open(H+'e10.py').read()
assert s.count('seen.add(key)')==1 and s.count('cand.sort()')==1
s=s.replace('seen.add(key)','seen.add(key);HIT.append((bb,hs,kat,dim,M,A,model,t[32:62]))').replace('cand.sort()','raise Stop;cand.sort()')
g={'__name__':'__main__','__file__':H+'e10.py','HIT':[],'Stop':Stop}
try: exec(compile(s,'e10','exec'),g)
except Stop: pass
import numpy as np,struct
d=np.array([math.sin(3.67),math.cos(3.67),0.0]);sisi=np.array([d[1],-d[0],0.0])
for bb,hs,kat,dim,M,A,model,raw in g['HIT']:
    a,e=0.0,40.0
    for o,v,lo,hi in ((x,d[0],bb[0],bb[3]),(y,d[1],bb[1],bb[4])):
        t1,t2=sorted(((lo-o)/v,(hi-o)/v));a=max(a,t1);e=min(e,t2)
    if a>e or bb[2]>z+3 or bb[5]<z+0.5: continue
    pv=np.array(struct.unpack_from('<3f',raw,0));m=np.array(struct.unpack_from('<9h',raw,12),float).reshape(3,3)/8192
    print(M[hs[0]][0])
    for h in dict.fromkeys(hs):
        if h not in M: continue
        off,ln=M[h][1:]
        T=np.concatenate([(W[:,3:6]@m+pv)[np.asarray(tri).reshape(-1,3)] for W,tri,_ in model(A[off:off+ln])[1]])
        v0=T[:,0];e1=T[:,1]-v0;e2=T[:,2]-v0;n=np.cross(e1,e2)
        tegak=np.abs(n[:,2])<0.5*np.linalg.norm(n,axis=1)
        P=np.cross(d,e2);det=(e1*P).sum(1);kena=[]
        for dz in (-2,-1,0,0.5,1):
            for k in (-1,0,1):
                tv=np.array([x,y,z+dz])+k*sisi-v0;Q=np.cross(tv,e1)
                with np.errstate(all='ignore'):
                    u=(tv*P).sum(1)/det;w=(Q@d)/det;t=(e2*Q).sum(1)/det
                ok=tegak&(np.abs(det)>1e-9)&(u>=0)&(w>=0)&(u+w<=1)&(t>0)&(t<40)
                if ok.any(): kena.append((t[ok].min(),dz,k))
        if kena: j,dz,k=min(kena);print('  %s: KENA jarak %.1f (tinggi %+.1f sisi %d), %d/15 sinar'%(M[h][0],j,dz,k,len(kena)))
        else: print('  %s: tidak kena, %d segitiga'%(M[h][0],len(T)))
