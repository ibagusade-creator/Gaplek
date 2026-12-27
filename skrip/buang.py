import glob,math,re,runpy,shutil,subprocess,time
H='/data/data/com.termux/files/home/'
def alat(n): return (glob.glob(H+n)+glob.glob(H+'*/'+n))[0]
o=subprocess.run(['python3',alat('cari.py')],cwd=H,capture_output=True,text=True,check=True).stdout
print(o)
N={n for n in re.findall(r'^(\S+) tri \d+ z',o,re.M) if n.startswith(('XB_','XS_','XO_'))}
assert N,'GAGAL: tidak ada bangunan terdeteksi'
d=runpy.run_path(alat('rambu.py'),run_name='__main__')
x,y,g=d['x'],d['y'],d['g']
T=sorted({(m,round((b[0]+b[3])/2,1),round((b[1]+b[4])/2,1)) for b,m in g['HIT'] if m in N and math.hypot(max(b[0]-x,0,x-b[3]),max(b[1]-y,0,y-b[4]))<6})
assert 1<=len(T)<=8,'GAGAL: ketemu %d benda'%len(T)
p=H+'e10.py'
L=open(p).read().split('\n')
i=[k for k,l in enumerate(L) if "if 'TREELINE' in M[hs[0]][0] and bb[0]<=3746.9" in l]
assert len(i)==1,'GAGAL: titik sisip tidak pas'
i=i[0]; s=L[i][:len(L[i])-len(L[i].lstrip())]
baru=[s+"if M[hs[0]][0]=='%s' and abs((bb[0]+bb[3])/2-(%s))<0.5 and abs((bb[1]+bb[4])/2-(%s))<0.5: print('buang',M[hs[0]][0]); continue"%t for t in T]
baru=[b for b in baru if b not in L]
assert baru,'GAGAL: semua itu sudah dibuang, penghalangnya benda lain'
shutil.copy(p,p+'.bak%d'%time.time())
L[i+1:i+1]=baru
open(p,'w').write('\n'.join(L))
print('OK',T,flush=True)
for f in ('e10.py','e11.py','e12.py'): subprocess.run(['python3',f],cwd=H,check=True)
subprocess.run('cp -r tiles /storage/emulated/0/IDM/PSP/GAME/MWVIEW/',shell=True,cwd=H,check=True)
print('SELESAI')
