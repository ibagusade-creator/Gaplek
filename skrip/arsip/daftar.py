import re,collections,statistics as st
H='/data/data/com.termux/files/home/'
class Stop(Exception): pass
s=open(H+'e10.py').read()
a="kat=M[hs[0]][0].split('_')[0]"
assert s.count(a)==1 and s.count('cand.sort()')==1,'titik sisip tidak pas'
s=s.replace(a,a+";HIT.append((struct.unpack_from('<6f',t),M[hs[0]][0]))").replace('cand.sort()','raise Stop;cand.sort()')
g={'__name__':'__main__','__file__':H+'e10.py','HIT':[],'Stop':Stop}
try: exec(compile(s,'e10','exec'),g)
except Stop: pass
R=collections.defaultdict(list)
for bb,n in g['HIT']:
    if n.startswith(('XB_','TRN_')) or 'TRACKBARRIER' in n: continue
    d=re.sub(r'(_1[A-Z])?(_\d+)*$','',n);d=re.sub(r'_?\d+[A-Z]?$','',d)
    R[d].append((bb[5]-bb[2],max(bb[3]-bb[0],bb[4]-bb[1]),bool(re.search(g['BENDA'],n))))
out=[]
for d,v in sorted(R.items(),key=lambda r:-len(r[1])):
    t=st.median(x[0] for x in v);w=st.median(x[1] for x in v)
    if len(v)>=5 and t>0.5 and w<15: out.append('%s %d t%.1f l%.1f %s'%(d,len(v),t,w,'Y' if v[0][2] else '-'))
open('/storage/emulated/0/MostWanted/daftar_benda.txt','w').write('\n'.join(out))
print('jenis: %d'%len(out));print('\n'.join(out[:60]))
