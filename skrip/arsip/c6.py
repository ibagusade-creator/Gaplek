import csv,re,struct,os
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
rows=[r for r in csv.reader(open(E('~/mw_idx.csv'))) if len(r)>4 and r[4].replace(' ','').lower()[:8]=='00000000' and int(r[3])>1000000]
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
for r in rows:
    o=(base[int(r[1])]+int(r[2]))*2048;f.seek(o);x=f.read(4096);ids=[];p=0
    while p+8<=len(x) and len(ids)<6:
        i,l=struct.unpack('<II',x[p:p+8]);ids.append('%x/%d'%(i,l));p+=8+l
    print(r[0],r[1],r[3],' '.join(ids))
for r in rows:
    if r[0]=='05592894': o=(base[int(r[1])]+int(r[2]))*2048
P=182992
f.seek(o+P+16)
for k in range(2):
    i,l=struct.unpack('<II',f.read(8));d=f.read(l);print('%08x len=%d'%(i,l))
    for q in range(0,min(l,160),32):print(' ',d[q:q+32].hex())
