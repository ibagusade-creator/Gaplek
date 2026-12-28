import re,os
import numpy as np
from PIL import Image
s=open(os.path.expanduser('~/t3.py')).read()
a="chev={h for h,n in N.items() if re.search('CHEV|ARROW|BARRIER',n)}"
b='''chev=set()
for h,v in T.items():
    w,ht,fm,d=v[:4]
    q=np.asarray(Image.frombytes('RGBA',(w,ht),d,'bcn',1 if fm==34 else 2)).astype(int)
    R,G,B=q[...,0],q[...,1],q[...,2]
    kuning=((R>110)&(G>90)&(B<80)).mean();hitam=((R<45)&(G<45)&(B<45)).mean()
    if kuning>0.25 and hitam>0.25: chev.add(h)
print('kuning-hitam',sorted(N[h] for h in chev))'''
assert s.count(a)==1
s=s.replace(a,b)
s=s.replace("print('tekstur',sorted(N[h] for h in chev if 'CHEV' in N[h]))","")
s=s.replace("h in N and 'CHEV' in N[h]","h in chev")
exec(compile(s,'t4','exec'))
