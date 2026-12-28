import glob,math,runpy,re,collections
import numpy as np
H='/data/data/com.termux/files/home/'
p=H+'e10.py'
s=open(p).read()
a=" or mn=='TRN_CT_PROPS_HIGHWAY1_02_CHOP_Q7_3_DEINST1_G81'"
assert s.count(a)<=1,'GAGAL: titik sisip tidak pas'
if a in s:
    s=s.replace(a,''); open(p,'w').write(s); print('BUANGAN HIGHWAY DIKEMBALIKAN')
d=runpy.run_path((glob.glob(H+'rambu.py')+glob.glob(H+'*/rambu.py'))[0],run_name='__main__')
x,y,z=d['x'],d['y'],d['z']
a=float([l for l in d['L'] if ' pos ' in l][-1].split(' pos ')[1].split()[3])
s,n=re.subn(r'(if not len\(tri\): continue\n\s+)pasang\(W,tri,h\)',r'\1_NM[len(parts)]=mn;pasang(W,tri,h)',s)
k="print('kontainer jalan'"
assert n==1 and s.count(k)==1,'GAGAL: titik sisip tidak pas'
s=s.replace(k,"_KP.extend(parts);raise _Stop;"+k)
class Stop(Exception): pass
g={'__name__':'__main__','__file__':p,'_NM':{},'_KP':[],'_Stop':Stop}
try: exec(compile(s,'e10','exec'),g)
except Stop: pass
O=np.array([x-6*math.sin(a),y-6*math.cos(a),z+2.2],float)
T=[];I=[]
for i,(W,t,h) in enumerate(g['_KP']):
    V=W[t,3:6].reshape(-1,3,3)
    lo=V.min((0,1));hi=V.max((0,1))
    if np.all(lo[:2]<O[:2]+1500) and np.all(hi[:2]>O[:2]-1500) and hi[2]>O[2]:
        T.append(V.astype(np.float32));I.append(np.full(len(V),i))
assert T,'GAGAL: tidak ada bidang di sekitar'
T=np.concatenate(T);I=np.concatenate(I)
A=T[:,0]-O.astype(np.float32);e1=T[:,1]-T[:,0];e2=T[:,2]-T[:,0]
q=np.cross(-A,e1);te=(e2*q).sum(1)
import os
_f='/storage/emulated/0/IDM/PSP/GAME/MWVIEW/tiles/tengok.txt'
_TK=float(open(_f).read()) if os.path.exists(_f) else 0.0
print('tengok',_TK)
hit=collections.defaultdict(list)
for el in range(-12,15,2):
    for az in range(-20,21,2):
        r=a+math.radians(az);ce=math.cos((math.radians(el)+_TK))
        D=np.array([math.sin(r)*ce,math.cos(r)*ce,math.sin((math.radians(el)+_TK))],np.float32)
        c=np.cross(D,e2);det=(e1*c).sum(1);ok=np.abs(det)>1e-6;inv=1/np.where(ok,det,1)
        u=(-A*c).sum(1)*inv;v=(q@D)*inv;t=te*inv
        m=ok&(u>=0)&(v>=0)&(u+v<=1)&(t>60)
        if m.any():
            j=np.where(m)[0];j=j[np.argmin(t[j])];hit[int(I[j])].append(float(t[j]))
for i,L in sorted(hit.items(),key=lambda c:-len(c[1]))[:25]:
    W,t,h=g['_KP'][i];V=W[t,3:6].reshape(-1,3)
    print('KENA %d jarak %.0f %s bagian %d ukuran %.0f x %.0f tinggi %+.0f..%+.0f tex %08x'%(len(L),min(L),g['_NM'].get(i,'(tanpa nama)'),i,*np.ptp(V,axis=0)[:2],V[:,2].min()-z,V[:,2].max()-z,h))
print('jumlah',sum(len(L) for L in hit.values()))
