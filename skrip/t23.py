import csv,re,struct,os
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
R={x[0]:x for x in csv.reader(open(E('~/mw_idx.csv')))}
def hh(s):
    x=0xFFFFFFFF
    for c in s.upper(): x=(x*33+ord(c))&0xFFFFFFFF
    return '%08x'%x
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
for fo in ('BMWM3','BMWM3GTR','BMWM3GTRE46'):
    for fn in ('GEOMETRY.BIN','TEXTURES.BIN'):
        h=hh('CARS\\%s\\%s'%(fo,fn))
        if h not in R: print(fo,fn,h,'tdk di indeks');continue
        r=R[h];o=(base[int(r[1])]+int(r[2]))*2048
        f.seek(o);n=struct.unpack('<II',f.read(8))[1]+8
        print(fo,fn,h,'arsip',r[1],'sektor',r[2],'ukuran',n)
        if fn=='GEOMETRY.BIN':
            f.seek(o);d=f.read(n)
            nm=sorted({m.group().decode() for m in re.finditer(rb'BMWM3[A-Z0-9]*_[A-Z0-9_]+',d)})
            print('  objek',len(nm),[x for x in nm if 'GRILL' in x][:6])
