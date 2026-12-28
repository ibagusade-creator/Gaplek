import os,struct,numpy as np
from PIL import Image,ImageDraw
D=os.path.expanduser('~/tiles')
L=open(D+'/tiles.txt').read().split('\n');h=L[0].split()
cx,cy,sc=float(h[1]),float(h[2]),float(h[5])
W,H=1650,1800
im=Image.new('L',(W,H),0);g=ImageDraw.Draw(im)
for l in L[1:]:
    if not l: continue
    d=open(D+'/'+l.split()[0],'rb').read()
    n=struct.unpack_from('<I',d,8)[0];t=struct.unpack_from('<%dI'%(2*n),d,12);p=12+8*n
    for k in range(n):
        nv,ni=t[2*k],t[2*k+1]
        V=np.frombuffer(d,'<f4',nv*6,p).reshape(nv,6);p+=nv*24
        I=np.frombuffer(d,'<u2',ni,p).reshape(-1,3);p+=ni*2
        x=(V[:,3]/sc+cx+1600)/4;y=(5200-(V[:,4]/sc+cy))/4
        P=np.stack([x,y],1)[I].reshape(-1,6)
        for q in P.tolist(): g.polygon(q,fill=255,outline=255)
im.save('/storage/emulated/0/Download/peta.png')
print('selesai')
