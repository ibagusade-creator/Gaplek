import csv,re,struct,os,collections,e10,t2
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='4b91a993'][0]
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
f.seek((base[int(r[1])]+int(r[2]))*2048);A=f.read(int(r[3]))
T=t2.olah(A)[1]
N={h:v[4].decode('latin1') for h,v in T.items()}
chev={h for h,n in N.items() if re.search('CHEV|ARROW|BARRIER',n)}
print('tekstur',sorted(N[h] for h in chev if 'CHEV' in N[h]))
C=collections.defaultdict(lambda:[0,set(),0.0])
for i,s,l in e10.kids(A,0,len(A)):
    if i!=0x80134000: continue
    nm=re.findall(rb'Scenery_([A-Za-z0-9_]+)',A[s+16:s+316])
    jalan=bool(nm and b'Road' in nm[0])
    for j,s2,l2 in e10.kids(A,s,s+l):
        if j!=0x80134010: continue
        mn,ps=e10.model(A[s2-8:s2+l2])
        if not any(h in N and 'CHEV' in N[h] for _,_,h in ps): continue
        k=(re.sub(r'[_0-9]+$','',mn)[:26],jalan);x=C[k];x[0]+=1
        for W,t,h in ps:
            x[1].add(N.get(h,'?%08x'%h))
        x[2]=max(x[2],max(float((W[:,3:5].max(0)-W[:,3:5].min(0)).max()) for W,t,h in ps))
for k,v in sorted(C.items(),key=lambda x:-x[1][2])[:14]:
    print(k[0],'jalan' if k[1] else 'objek',v[0],'%.0fm'%v[2],sorted(v[1])[:4])
