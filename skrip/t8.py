import csv,re,struct,os,collections
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='4c937012'][0]
o=(base[int(r[1])]+int(r[2]))*2048
n=int(r[3]) or (48<<20)
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
f.seek(o);d=f.read(n);n=len(d)
print('size',n)
H=['cc772afb','70768157','1b049702','4c95c6f8','3617dcfc','bd1f0e0a','721aff7c','4cdebfca','7b220ddf','0ab88f5d','e7e4ef49','60f8b13c','d195be56','bd1f0e0a']
P={bytes.fromhex(h)[::-1]:h for h in H}
hits=[(m.start(),h) for k,h in P.items() for m in re.finditer(re.escape(k),d)]
print('hit',len(hits),sorted({h for _,h in hits}))
def walk(s,e,x,path):
    p=s
    while p+8<=e:
        i,z=struct.unpack('<II',d[p:p+8])
        if i==0 and z==0: p+=8;continue
        if p+8+z>e: return path
        if p<=x<p+8+z:
            path.append('%x@%d/%d'%(i,p,z))
            if i&0x80000000: return walk(p+8,p+8+z,x,path)
            return path
        p+=8+z
    return path
top=collections.Counter()
p=0
while p+8<=n:
    i,z=struct.unpack('<II',d[p:p+8])
    if p+8+z>n: break
    top['%x'%i]+=1;p+=8+z
print('top',dict(top),'akhir',p)
seen=set()
for x,h in sorted(hits)[:12]:
    print(h,x,walk(0,n,x,[]))
