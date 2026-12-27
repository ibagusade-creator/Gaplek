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
s=s.replace('seen.add(key)','seen.add(key);HIT.append((bb,hs,kat,dim,M))').replace('cand.sort()','raise Stop;cand.sort()')
g={'__name__':'__main__','__file__':H+'e10.py','HIT':[],'Stop':Stop}
try: exec(compile(s,'e10','exec'),g)
except Stop: pass
M=g['HIT'][0][4];R=[]
for bb,hs,kat,dim,_ in g['HIT']:
    a,e=0.0,40.0
    for o,v,lo,hi in ((x,d[0],bb[0],bb[3]),(y,d[1],bb[1],bb[4])):
        t1,t2=sorted(((lo-o)/v,(hi-o)/v));a=max(a,t1);e=min(e,t2)
    if a<=e and bb[2]<=z+3 and bb[5]>=z+0.5:
        h=next(q for q in ((hs[0],) if kat=='XB' and dim>80 else (hs[2],hs[1],hs[0])) if q in M)
        R.append((a,dim,M[hs[0]][0],M[h][0]))
print('mobil dunia %.1f %.1f %.1f, kena %d'%(x,y,z,len(R)))
for a,dim,n,p in sorted(R)[:20]: print('jarak %.1f ukuran %.0f %s -> dipakai %s'%(a,dim,n,p))
