import csv,re,struct,os
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
for r in csv.reader(open(E('~/mw_idx.csv'))):
    if r[0]=='05592894': o=(base[int(r[1])]+int(r[2]))*2048
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
P=182992+8+8
f.seek(o+P);i,l=struct.unpack('<II',f.read(8));d=f.read(l)
print('%08x'%i,l);print(' '.join(re.findall(rb'[ -~]{6,}',d)[0:1] and [x.decode() for x in re.findall(rb'[ -~]{6,}',d)]))
i,l=struct.unpack('<II',f.read(8));d=f.read(l);print('%08x'%i,l)
for k in range(0,64,8):print(' ',struct.unpack('<2I',d[k:k+8]))
print('...tail');
for k in range(l-24,l,8):print(' ',struct.unpack('<2I',d[k:k+8]))
f.seek(o);x=f.read(6000000);S=set(m.decode() for m in re.findall(rb'[A-Za-z0-9_\\\.]{10,}',x))
print(len(S),'nama teks');print('\n'.join(sorted(S)[:25]))
