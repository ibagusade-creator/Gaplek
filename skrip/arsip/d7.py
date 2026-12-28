import csv,re,struct,os
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='a7539b87'][0]
o=(base[int(r[1])]+int(r[2]))*2048
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
for name,P in (('3414a',120),('34152',94456),('34153',150312),('34146',74756),('3b800',472928)):
    f.seek(o+P);i,l=struct.unpack('<II',f.read(8));d=f.read(l)
    best=[]
    for s in (12,16,20,24,28,32,36,40,44,48):
        n=len(d)//s;ok=0
        for k in range(min(n,400)):
            v=struct.unpack('<3f',d[k*s:k*s+12])
            if all(a==a and abs(a)<1e5 and (abs(a)>1e-4 or a==0) for a in v):ok+=1
        best.append((ok/min(n,400),s))
    best.sort(reverse=True)
    print(name,'len',l,'stride terbaik',[(round(a,2),s) for a,s in best[:3]])
    print('  ',d[:48].hex())
