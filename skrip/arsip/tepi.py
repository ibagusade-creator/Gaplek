import numpy as np
from PIL import Image,ImageDraw,ImageFont
np.seterr(all='ignore')
H='/data/data/com.termux/files/home/'
s=open(H+'cari.py').read()
a="for W,tri,th in ps: cek('JALAN '+mn,W[tri,3:6].astype(float))"
b="M={};jalan=set()"
assert s.count(a)==1 and s.count(b)==1,'titik tidak pas'
class Stop(Exception): pass
R=[]
def CATAT(mn,P):
    if 'ROAD' in mn: R.extend(P[np.hypot(*(P[:,:,:2].mean(1)-G['pos']).T)<60])
G={'__name__':'__main__','CATAT':CATAT,'Stop':Stop}
try: exec(s.replace(a,"for W,tri,th in ps: CATAT(mn,W[tri,3:6].astype(float))").replace(b,"raise Stop"),G)
except Stop: pass
pos=G['pos'];ang=G['ang'];C=G['Cc'];SC=G['SC'];R=np.array(list({tuple(sorted(tuple(np.round(p,1).tolist()) for p in t)):t for t in R}.values()))
g=np.fromfile(H+'tiles/garis.bin','<f4',offset=8).reshape(-1,5)
P=g[:,0:2]/SC+C[:2];D=g[:,2:4]/SC+C[:2]-P;DD=np.maximum((D*D).sum(1),1e-9)
def berpagar(m):
    t=np.clip(((m-P)*D).sum(1)/DD,0,1)
    return np.linalg.norm(P+t[:,None]*D-m,axis=1).min()<1
def ada_jalan(q,h):
    o=R[:,0];u=R[:,1]-o;v=R[:,2]-o;w=q-o[:,:2]
    den=u[:,0]*v[:,1]-v[:,0]*u[:,1]
    x=(w[:,0]*v[:,1]-v[:,0]*w[:,1])/den;y=(u[:,0]*w[:,1]-w[:,0]*u[:,1])/den
    m=(np.abs(den)>1e-6)&(x>=-.001)&(y>=-.001)&(x+y<=1.001)
    return (np.abs(o[m,2]+x[m]*u[m,2]+y[m]*v[m,2]-h)<0.6).any()
E={}
for t in R:
    for i in range(3):
        p,q,c=t[i],t[(i+1)%3],t[(i+2)%3]
        k=tuple(sorted((tuple(np.round(p,1).tolist()),tuple(np.round(q,1).tolist()))))
        E.setdefault(k,[]).append((p,q,c))
def px(v): return (500+(v[0]-pos[0])*20,500-(v[1]-pos[1])*20)
im=Image.new('RGB',(1000,1000));d=ImageDraw.Draw(im)
try: huruf=ImageFont.load_default(size=26)
except TypeError: huruf=None
for t in R: d.polygon([px(v) for v in t],fill=(60,60,60),outline=(100,100,100))
for p,v in zip(P,D):
    if np.hypot(*(p+v/2-pos))<50: d.line([px(p),px(p+v)],fill=(255,60,60),width=4)
calon=[]
for v in E.values():
    if len(v)!=1: continue
    p,q,c=v[0];m=(p+q)/2;e=q[:2]-p[:2];l=np.linalg.norm(e)
    if l<0.1 or np.linalg.norm(m[:2]-pos)>20 or berpagar(m[:2]): continue
    n=np.array([e[1],-e[0]])/l
    if n@(c[:2]-m[:2])>0: n=-n
    if ada_jalan(m[:2]+n*2,m[2]): continue
    calon.append([*((p[:2]-C[:2])*SC),*((q[:2]-C[:2])*SC),((p[2]+q[2])/2-C[2])*SC])
    d.line([px(p),px(q)],fill=(0,255,0),width=4)
    d.text(px(m[:2]),str(len(calon)),fill=(255,255,255),font=huruf)
d.line([px(pos),px(pos+3*np.array([np.sin(ang),np.cos(ang)]))],fill=(40,160,255),width=6)
np.array(calon,'<f4').tofile(H+'tepi_calon.bin')
im.save('/storage/emulated/0/Gapleknfs/tepi.png')
print('selesai, calon',len(calon))
