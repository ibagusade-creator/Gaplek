import os,re
h=os.path.expanduser
base={}
for l in open(h('~/mw_list.txt')):
    m=re.match(r'(\d+) (\d+) NFS/ZZDATA(\d+)\.BIN',l)
    if m: base[int(m[3])]=int(m[2])*2048
rows=[l.strip().split(',') for l in open(h('~/mw_idx.csv'))]
idx={int(r[0],16) for r in rows}
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
pat=re.compile(rb'[A-Z0-9_.\\-]{5,48}')
toks=set()
for r in rows:
    if r[4] in('80134000','b3300000','0003a100','00e34010'):
        f.seek(base[int(r[1])]+int(r[2])*2048);toks.update(t.decode() for t in pat.findall(f.read(int(r[3]))) if re.search(rb'[A-Z]',t))
print('token',len(toks))
def H(s):
    x=0xFFFFFFFF
    for c in s.encode():x=(x*33+c)&0xFFFFFFFF
    return x
pre=['','CARS\\','TRACKS\\','FRONTEND\\']
suf=['','\\GEOMETRY.BIN','\\TEXTURES.BIN','\\VINYLS.BIN']
fd={}
for t in toks:
    for p in pre:
        for s in suf:
            n=p+t+s;k=H(n)
            if k in idx:fd[k]=n
open(h('~/mw_names.csv'),'w').write(''.join('%08x,%s\n'%kv for kv in sorted(fd.items())))
print('cocok',len(fd),'dari',len(idx))
for k,n in sorted(fd.items(),key=lambda x:x[1])[:40]:print(n)
