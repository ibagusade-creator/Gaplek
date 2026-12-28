import csv,re,struct,os,collections
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
R={x[0]:x for x in csv.reader(open(E('~/mw_idx.csv')))}
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
for h,fn in (('11a65899','BMWM3_GEOM.BIN'),):
    r=R[h];o=(base[int(r[1])]+int(r[2]))*2048
    f.seek(o);n=struct.unpack('<II',f.read(8))[1]+8;f.seek(o);d=f.read(n)
    open(E('~/'+fn),'wb').write(d);print(fn,n)
nm=sorted({m.group().decode().split('_',1)[1] for m in re.finditer(rb'BMWM3_[A-Z0-9_]+',d)})
g=collections.defaultdict(list)
for x in nm: g[re.sub(r'_[A-Z]$','',x)].append(x[-1])
print(len(g),'grup')
for k in sorted(g):
    if not k.startswith(('KIT00_BODY','KIT00_INTERIOR','KIT00_TIRE')) : print(k,''.join(g[k]))
