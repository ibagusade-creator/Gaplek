import struct,math,numpy as np
from PIL import Image,ImageDraw
M='/data/data/com.termux/files/home/';H=M+'tiles/'
L=open(H+'tiles.txt').read().split('\n');h=L[0].split()
C=np.array([float(v) for v in h[1:4]]);SC=float(h[5])
p=[l.split() for l in open('/storage/emulated/0/IDM/PSP/GAME/MWVIEW/tiles/log.txt') if ' pos ' in l][-1];i=p.index('pos')
pos=np.array([float(p[i+1]),float(p[i+2])])/SC+C[:2];kz=float(p[i+3]);a=float(p[i+4])
S=np.frombuffer(open(H+'garis.bin','rb').read(),'<f4',offset=8).reshape(-1,5)[:,:4].astype(float).reshape(-1,2,2)
nb=len(open(M+'pagar_jalan.bin','rb').read())//20
def jarak(S):
    q=S[:,0];d=S[:,1]-q;t=np.clip(((pos-q)*d).sum(1)/np.maximum((d*d).sum(1),1e-9),0,1)
    return np.linalg.norm(q+d*t[:,None]-pos,axis=1).min()
if jarak(S/SC+C[:2])<jarak(S): S=S/SC+C[:2]
def px(q): return (500+(q[0]-pos[0])*12.5,500-(q[1]-pos[1])*12.5)
tri=[]
for l in L[1:]:
    if not l: continue
    d=open(H+l.split()[0],'rb').read()
    n=struct.unpack_from('<I',d,8)[0];t=struct.unpack_from('<%dI'%(2*n),d,12);o=12+8*n
    for k in range(n):
        nv,ni=t[2*k],t[2*k+1]
        V=np.frombuffer(d,'<f4',nv*6,o).reshape(nv,6);o+=nv*24
        I=np.frombuffer(d,'<u2',ni,o).reshape(-1,3);o+=ni*2
        P=(V[:,3:6]/SC+C)[I]
        for T in P[(np.abs(P[:,:,:2]-pos).max(2)<40).any(1)]:
            u=np.cross(T[1]-T[0],T[2]-T[0]);ln=np.linalg.norm(u)
            dz=T[:,2].mean()-(kz/SC+C[2])
            if ln>1e-6 and abs(u[2])>0.7*ln and -20<dz<4: tri.append((dz,T[:,:2]))
im=Image.new('RGB',(1000,1000));g=ImageDraw.Draw(im)
for dz,T in sorted(tri,key=lambda x:x[0]):
    warna=(20,40,110) if dz<-1.5 else (110,70,30) if dz>1.5 else (55,55,55)
    g.polygon([px(v) for v in T],fill=warna,outline=(100,100,100))
for k,s in enumerate(S):
    if np.abs(s-pos).max(1).min()<60:
        g.line([px(s[0]),px(s[1])],fill=(255,220,0) if k>=len(S)-nb else (255,60,60),width=3)
g.line([px(pos),px(pos+4*np.array([math.sin(a),math.cos(a)]))],fill=(0,255,0),width=4)
g.ellipse([494,494,506,506],fill=(0,255,0))
im.save('/storage/emulated/0/Gapleknfs/peta_select.png')
print('selesai')
