import os,re,struct
from collections import Counter
h=os.path.expanduser
base={}
for l in open(h('~/mw_list.txt')):
    m=re.match(r'(\d+) (\d+) NFS/ZZDATA(\d+)\.BIN',l)
    if m: base[int(m[3])]=int(m[2])*2048
rows={int(x[0],16):x for x in (l.strip().split(',') for l in open(h('~/mw_idx.csv')))}
r=rows[int('38b8214a',16)]
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
f.seek(base[int(r[1])]+int(r[2])*2048);d=f.read(int(r[3]))
open(h('~/t1.bin'),'wb').write(d)
def kids(o,e):
    q=[]
    while o+8<=e:
        i,z=struct.unpack('<II',d[o:o+8]);q.append((i,o+8,z));o+=8+z
    return q
t=kids(0,len(d))
print('atas',[('%08x'%i,z) for i,b,z in t][:8])
C=Counter()
def walk(o,e,dp):
    for i,b,z in kids(o,e):
        if i:C[i]+=1
        if i&0x80000000 and dp<5 and b+z<=e:walk(b,b+z,dp+1)
walk(0,len(d),0)
print('id terbanyak',[('%08x'%k,v) for k,v in C.most_common(12)])
top=t[0]
sol=[k for k in kids(top[1],top[1]+top[2]) if k[0]==0x80134010]
print('solid',len(sol))
mn=[9e9]*3;mx=[-9e9]*3
for n,(i,b,z) in enumerate(sol):
    for ci,cb,cz in kids(b,b+z):
        if ci==0x134011:
            body=d[cb:cb+cz]
            a=struct.unpack_from('<3f',body,0x20);c=struct.unpack_from('<3f',body,0x30)
            mn=[min(mn[j],a[j]) for j in range(3)];mx=[max(mx[j],c[j]) for j in range(3)]
            m=re.search(rb'[A-Z][A-Z0-9_]{5,}',body)
            if n<14:print(n,z,m.group().decode() if m else '-','c=%.1f %.1f %.1f s=%.1f %.1f %.1f'%tuple([(a[j]+c[j])/2 for j in range(3)]+[c[j]-a[j] for j in range(3)]))
print('kotak gabungan',[round(x) for x in mn],[round(x) for x in mx])
