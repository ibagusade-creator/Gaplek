import glob,math,re
H='/data/data/com.termux/files/home/'
for f in glob.glob(H+'tiles/*'):
    b=open(f,'rb').read(200)
    if b[:2]==b'C ': C=[float(v) for v in b.split()[1:4]];break
L=open('/storage/emulated/0/IDM/PSP/GAME/MWVIEW/tiles/log.txt').read().split('\n')
w=[l for l in L if ' pos ' in l][-1].split();i=w.index('pos')
x,y,z=[float(w[i+1+k])/0.05+C[k] for k in range(3)]
class Stop(Exception): pass
s=open(H+'e10.py').read()
a="kat=M[hs[0]][0].split('_')[0]"
assert s.count(a)==1 and s.count('cand.sort(')==1,'titik sisip tidak pas'
s=s.replace(a,a+";HIT.append((struct.unpack_from('<6f',t),M[hs[0]][0]))").replace('cand.sort(','raise Stop;cand.sort(')
g={'__name__':'__main__','__file__':H+'e10.py','HIT':[],'Stop':Stop}
try: exec(compile(s,'e10','exec'),g)
except Stop: pass
R=set()
for bb,n in g['HIT']:
    j=math.hypot((bb[0]+bb[3])/2-x,(bb[1]+bb[4])/2-y)
    if j<10: R.add((round(j,1),n,bool(re.search(g['BENDA'],n)),round(bb[5]-bb[2],1),round(bb[2]-z,1)))
print('sekitar mobil: %d'%len(R))
for j,n,k,t,d in sorted(R)[:20]: print('%.1f m %s benda=%s tinggi %.1f dasar %+.1f'%(j,n,'YA' if k else 'TIDAK',t,d))
