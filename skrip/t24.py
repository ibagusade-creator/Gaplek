import csv,re,struct,os,collections
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
R={x[0]:x for x in csv.reader(open(E('~/mw_idx.csv')))}
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
S={}
for fo,h in (('BMWM3','11a65899'),('BMWM3GTR','9ae2eea6'),('BMWM3GTRE46','c0889415')):
    r=R[h];o=(base[int(r[1])]+int(r[2]))*2048
    f.seek(o);n=struct.unpack('<II',f.read(8))[1]+8;f.seek(o);d=f.read(n)
    S[fo]={m.group().decode().split('_',1)[1] for m in re.finditer(rb'BMWM3[A-Z0-9]*_[A-Z0-9_]+',d)}
a,b,c=S['BMWM3GTR'],S['BMWM3GTRE46'],S['BMWM3']
print('E46 saja:',sorted(b-a))
print('GTR saja:',sorted(a-b))
print('BMWM3 bukan di GTR (10 pertama):',sorted(c-a)[:10])
k=collections.Counter(re.match(r'KIT(\d+)',x).group(1) for x in c if x.startswith('KIT'))
print('KIT di BMWM3:',dict(sorted(k.items())))
