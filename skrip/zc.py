import struct,re,os
from collections import Counter,defaultdict
h=os.path.expanduser
d=open(h('~/ZDIR.BIN'),'rb').read()
R=[struct.unpack('<6I',d[i*24:i*24+24]) for i in range(len(d)//24)]
base={}
for l in open(h('~/mw_list.txt')):
    m=re.match(r'(\d+) (\d+) NFS/ZZDATA(\d+)\.BIN',l)
    if m: base[int(m[3])]=int(m[2])*2048
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
C=Counter();S=defaultdict(int);out=open(h('~/mw_idx.csv'),'w')
for r in R:
    f.seek(base[r[1]]+r[2]*2048);m=f.read(4)
    k='%08x'%struct.unpack('<I',m)[0] if len(m)==4 else 'kosong'
    C[k]+=1;S[k]+=r[4]
    out.write('%08x,%d,%d,%d,%s\n'%(r[0],r[1],r[2],r[4],k))
for k,c in C.most_common(25):print(k,c,S[k])
