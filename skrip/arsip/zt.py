import os,re,struct
from collections import Counter
h=os.path.expanduser
base={}
for l in open(h('~/mw_list.txt')):
    m=re.match(r'(\d+) (\d+) NFS/ZZDATA(\d+)\.BIN',l)
    if m: base[int(m[3])]=int(m[2])*2048
def H(s):
    v=0xFFFFFFFF
    for c in s.encode():v=(v*33+c)&0xFFFFFFFF
    return v
rows=[l.strip().split(',') for l in open(h('~/mw_idx.csv'))]
w=H('CARS\\BMWM3GTR\\TEXTURES.BIN')
r=[x for x in rows if int(x[0],16)==w][0]
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
f.seek(base[int(r[1])]+int(r[2])*2048);d=f.read(int(r[3]))
open(h('~/BMWM3GTR_TEX.BIN'),'wb').write(d)
print('ukuran',len(d))
C=Counter();n=[0];big=[0,0]
def walk(o,e,dp):
    while o+8<=e:
        i,s=struct.unpack('<II',d[o:o+8]);b=o+8
        if i:
            C[i]+=1
            if n[0]<40 and dp<3:print('  '*dp+'%08x'%i,s,'@',o);n[0]+=1
            if i&0x80000000 and b+s<=e:walk(b,b+s,dp+1)
            elif s>big[1]:big[:]=[b,s]
        o=b+s
walk(0,len(d),0)
print('jumlah per id:',[('%08x'%k,v) for k,v in C.most_common(10)])
nm=[];[nm.append(t.decode()) for t in re.findall(rb'[A-Za-z0-9_]{6,}',d) if t.decode() not in nm]
print('nama:',nm[:30])
print('terbesar',big,d[big[0]:big[0]+48].hex(' '))
