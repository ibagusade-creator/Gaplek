import struct,re,os
from collections import Counter
d=open(os.path.expanduser('~/ZDIR.BIN'),'rb').read()
n=len(d)//24
R=[struct.unpack('<6I',d[i*24:i*24+24]) for i in range(n)]
print('rekaman',n,'sisa',len(d)%24)
print('terurut',all(R[i][0]<=R[i+1][0] for i in range(n-1)))
sz={}
for l in open(os.path.expanduser('~/mw_list.txt')):
    m=re.match(r'(\d+) (\d+) NFS/ZZDATA(\d+)\.BIN',l)
    if m: sz[int(m[3])]=int(m[1])
print('per arsip',sorted(Counter(r[1] for r in R).items()))
for c in (3,4):
    print('kolom',c,'sbg ukuran muat:',sum(1 for r in R if r[1] in sz and r[2]*2048+r[c]<=sz[r[1]]),'/',n)
def H(s):
    h=0xFFFFFFFF
    for ch in s.upper().encode():h=(h*33+ch)&0xFFFFFFFF
    return h
ix={r[0]:r for r in R}
for nm in ['CARS\\BMWM3GTRE46\\GEOMETRY.BIN','CARS\\BMWM3GTRE46\\TEXTURES.BIN','CARS\\BMWM3GTRE46\\VINYLS.BIN','CARS\\BMWM3GTR\\GEOMETRY.BIN']:
    print(nm,ix.get(H(nm)))
