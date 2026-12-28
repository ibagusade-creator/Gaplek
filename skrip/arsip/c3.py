import csv,re,sys,os
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
for r in csv.reader(open(E('~/mw_idx.csv'))):
    if r[0]=='05592894': a,s=int(r[1]),int(r[2])
o=(base[a]+s)*2048
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
for p,n in ((602112,200),(1195520,132)):
    f.seek(o+p);print('@%d'%p);d=f.read(n)
    for i in range(0,n,32):print(d[i:i+32].hex())
