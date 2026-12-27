import os,re,struct
from collections import Counter
h=os.path.expanduser
base={}
for l in open(h('~/mw_list.txt')):
    m=re.match(r'(\d+) (\d+) NFS/ZZDATA(\d+)\.BIN',l)
    if m: base[int(m[3])]=int(m[2])*2048
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
f.seek(base[7]+40072*2048);d=f.read(731264)
open(h('~/BMWM3GTR_GEOM.BIN'),'wb').write(d)
C=Counter();n=[0]
def walk(o,e,dp):
    while o+8<=e:
        i,s=struct.unpack('<II',d[o:o+8]);b=o+8
        if i:
            C[i]+=1
            if n[0]<45 and dp<2:print('  '*dp+'%08x'%i,s,'@',o);n[0]+=1
            if i&0x80000000 and dp<4 and b+s<=e:walk(b,b+s,dp+1)
        o=b+s
walk(0,len(d),0)
print('jumlah per id:');[print('%08x'%k,v) for k,v in C.most_common(15)]
