import csv,re,struct,os
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
rows=[r for r in csv.reader(open(E('~/mw_idx.csv'))) if len(r)>4 and r[4].replace(' ','').lower()[:8]=='00000000']
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
def off(r):return (base[int(r[1])]+int(r[2]))*2048
big=[r for r in rows if r[0]=='05592894'][0];o=off(big)
f.seek(o+182992+16);i,l=struct.unpack('<II',f.read(8));e=f.tell()+l;print('%08x'%i,l)
while f.tell()+8<=e:
    i,l=struct.unpack('<II',f.read(8))
    if i==0:f.seek(l,1);continue
    d=f.read(l);print('%08x len=%d'%(i,l))
    if i==0x134002:print(' ',re.findall(rb'[ -~]{4,}',d),d[:48].hex())
    if i==0x134003:
        for k in range(0,96,24):print(' ',d[k:k+24].hex())
print('--- berkas kecil')
for r in rows:
    if int(r[3])<=1000000:
        f.seek(off(r));print(r[0],r[1],r[3],f.read(40).hex())
