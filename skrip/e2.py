import csv,re,struct,os,collections
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='4b91a993'][0]
o=(base[int(r[1])]+int(r[2]))*2048;sz=int(r[3])
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb');p=0;c=collections.Counter();b=collections.Counter()
while p+8<=sz:
    f.seek(o+p);i,l=struct.unpack('<II',f.read(8))
    if l>sz: break
    if i==0x80134000:
        f.seek(o+p+24);d=f.read(300);m=re.findall(rb'Scenery_([A-Za-z0-9_]+)',d)
        k=re.sub(r'\d+','#',m[0].decode()) if m else '?'
        c[k]+=1;b[k]+=l
    p+=8+l
for k,n in c.most_common(14):print(n,b[k]//1024,'KB',k[:55])
print(len(c),'jenis')
