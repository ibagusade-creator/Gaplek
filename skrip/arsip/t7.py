import csv,re,struct,os,bisect
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
rows=[]
for r in csv.reader(open(E('~/mw_idx.csv'))):
    try: rows.append(((base[int(r[1])]+int(r[2]))*2048,r[0],r[1]))
    except: pass
rows.sort();st=[x[0] for x in rows]
H=['cc772afb','70768157','1b049702','4c95c6f8','3617dcfc','bd1f0e0a','721aff7c','4cdebfca']
P={bytes.fromhex(h)[::-1]+b'\0'*4:h for h in H}
hits={}
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
a=min(base.values())*2048;f.seek(a);pos=a;C=1<<26;tail=b''
while True:
    b=f.read(C)
    if not b: break
    d=tail+b;b0=pos-len(tail)
    for k,h in P.items():
        i=d.find(k)
        while i>=0:
            off=b0+i;j=bisect.bisect_right(st,off)-1
            hits.setdefault(rows[j][1],[rows[j][0],rows[j][2],set()])[2].add(h);i=d.find(k,i+1)
    tail=d[-8:];pos+=len(b)
print('selesai',len(hits),'berkas')
tp=[];ot=0
for k,(o,a,hs) in hits.items():
    f.seek(o);b=f.read(4)
    if b==b'\x00\x00\x30\xb3': tp.append((k,a,sorted(hs)))
    else: ot+=1
print('TPK:');[print(x) for x in tp[:20]]
print('non-TPK berkas:',ot)
import collections
nm=dict((r[0],r[1]) for r in csv.reader(open(E('~/mw_names.csv'))) if len(r)>1)
c=collections.Counter();ex={}
for k,(o,a,hs) in hits.items():
    f.seek(o);b=f.read(4).hex();c[b]+=1;ex.setdefault(b,[]).append((k,nm.get(k,'?'),len(hs)))
for b,n in c.most_common(): print(b,n,ex[b][:4])
