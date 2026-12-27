import os,re
from collections import Counter
h=os.path.expanduser
rows=[l.strip().split(',') for l in open(h('~/mw_idx.csv'))]
idx={int(r[0],16) for r in rows}
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb');f.seek(265*2048);x=f.read(4739072)
strs=set(t.decode().upper() for t in re.findall(rb'[A-Za-z0-9_.\\%-]{4,80}',x))
fd={}
for l in open(h('~/mw_names.csv')):
    k,n=l.strip().split(',',1);fd[int(k,16)]=n
def H(s):
    v=0xFFFFFFFF
    for c in s.encode():v=(v*33+c)&0xFFFFFFFF
    return v
for s in strs:
    for v in {s,s.lstrip('\\')}:
        if H(v) in idx:fd[H(v)]=v
words=set(w for w in strs if re.fullmatch(r'[A-Z0-9_]{3,24}',w))
for n in list(fd.values()):
    m=re.match(r'CARS\\([^\\]+)\\',n)
    if m:words.add(m[1])
fm=[s for s in strs if '%S' in s]
print('format',len(fm),'kata',len(words))
for m in fm:
    for w in words:
        n=m.replace('%S',w)
        if '%' not in n and H(n) in idx:fd[H(n)]=n
open(h('~/mw_names.csv'),'w').write(''.join('%08x,%s\n'%kv for kv in sorted(fd.items())))
print('cocok',len(fd),'dari',len(idx))
print(Counter(n.split('\\')[0] for n in fd.values()).most_common(15))
for n in sorted(n for n in fd.values() if not n.startswith('CARS\\'))[:50]:print(n)
