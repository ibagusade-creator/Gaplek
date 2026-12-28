import csv,re,struct,os
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='a7539b87'][0]
o=(base[int(r[1])]+int(r[2]))*2048
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
f.seek(o+1324352);i,l=struct.unpack('<II',f.read(8));d=f.read(l)
print('%08x len=%d'%(i,l),'rekaman',l//24)
R=[d[k:k+24] for k in range(0,l,24)]
for x in R[:6]:
    print(x.hex(),['%.2f'%v for v in struct.unpack('<4f',x[:16])],struct.unpack('<2I',x[16:24]))
for c in range(6):
    v=[struct.unpack('<f',x[c*4:c*4+4])[0] for x in R];v=[a for a in v if a==a and abs(a)<1e7]
    print('kolom',c,'float min/maks',min(v) if v else None,max(v) if v else None,'jumlah valid',len(v))
print('hash unik @16:',len(set(x[16:20] for x in R)),' nilai @20 unik:',len(set(x[20:24] for x in R)))
print('contoh @20:',[x[20:24].hex() for x in R[:8]])
