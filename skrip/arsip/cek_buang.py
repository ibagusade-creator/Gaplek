import collections,re,struct
import numpy as np
H='/data/data/com.termux/files/home/'
T='/storage/emulated/0/IDM/PSP/GAME/MWVIEW/tiles/'
p=[l.split() for l in open(T+'log.txt') if ' pos ' in l][-1];i=p.index('pos')
h=open(H+'tiles/tiles.txt').readline().split()
pos=np.array([float(p[i+1]),float(p[i+2])])/float(h[5])+np.array([float(h[1]),float(h[2])])
class Stop(Exception): pass
def dekat(raw): return np.linalg.norm(np.array(struct.unpack_from('<2f',raw,0))-pos)<80
def jalan(nama):
    s=open(H+nama).read()
    a="'XW_FDBRICK8MFENCE')): continue";b='txm=min(';c='cand.sort()'
    assert s.count(a)==1 and s.count(b)==1 and s.count(c)==1,'titik tidak pas'
    s=s.replace(a,"'XW_FDBRICK8MFENCE')): DROP.append((M[h][0],raw[:12]));continue").replace(b,'raise Stop;txm=min(')
    s=s.replace(c,"KAND.extend([(M[x[4]][0],x[5][:12]) for x in cand]);cand.sort()")
    g={'__name__':'__main__','__file__':H+'e10.py','DROP':[],'KAND':[],'Stop':Stop}
    try: exec(compile(s,'e10','exec'),g)
    except Stop: return g['DROP'],g['KAND']
    raise SystemExit('tidak berhenti di titik yang benar')
A,_=jalan('e10.py.sebelum-lod');B,K=jalan('e10.py')
a=collections.Counter(n for n,r in A if dekat(r));b=collections.Counter(n for n,r in B if dekat(r))
print('=== HASIL === terbuang dekat: sebelum',sum(a.values()),'sesudah',sum(b.values()))
for n,j in b.most_common(20): print('buang %d (dulu %d) %s'%(j,a[n],n))
print('--- calon pembatas/rambu/pohon')
c=collections.Counter(n for n,r in K if dekat(r) and re.search('BARR|CHEVR|GUARD|^XT_',n))
for n,j in c.most_common(15): print('%d %s'%(j,n))
