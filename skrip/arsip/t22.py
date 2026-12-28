import csv,re,os,bisect
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
rows=[]
for r in csv.reader(open(E('~/mw_idx.csv'))):
    try: rows.append(((base[int(r[1])]+int(r[2]))*2048,r[0]))
    except: pass
rows.sort();st=[x[0] for x in rows]
nm=dict((r[0],r[1]) for r in csv.reader(open(E('~/mw_names.csv'))) if len(r)>1)
P={bytes.fromhex('70768157')[::-1]:'70768157',bytes.fromhex('4cdebfca')[::-1]:'4cdebfca'}
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
a=min(base.values())*2048;f.seek(a);pos=a;tail=b'';R={}
while True:
    b=f.read(1<<26)
    if not b:break
    d=tail+b;b0=pos-len(tail)
    for k,h in P.items():
        i=d.find(k)
        while i>=0:
            j=bisect.bisect_right(st,b0+i)-1;R.setdefault((h,rows[j][1]),[0,rows[j][0]])[0]+=1;i=d.find(k,i+1)
    tail=d[-4:];pos+=len(b)
n=0
for (h,fl),(c,o) in sorted(R.items()):
    f.seek(o);m=f.read(4).hex()
    if m!='00401380':
        print(h,fl,nm.get(fl,'?'),'x',c,'awal',m);n+=1
print('berkas non-geometri',n,'dari',len(R))
