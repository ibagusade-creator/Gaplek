import csv,re,struct,os,collections
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
R={r[0]:r for r in csv.reader(open(E('~/mw_idx.csv'))) if len(r)>4}
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
def get(h):
    r=R[h];return (base[int(r[1])]+int(r[2]))*2048,int(r[3])
def hd(o,p):
    f.seek(o+p);return struct.unpack('<II',f.read(8))
o,sz=get('05592894');S=set();p=0
while p+8<=sz:
    i,l=hd(o,p)
    if l>sz: break
    if i==0x80134000:
        q=p+8;e=p+8+l
        while q+8<=e:
            ci,cl=hd(o,q)
            if ci==0x80134010:
                w=q+8
                while w+8<=q+8+cl:
                    si,sl=hd(o,w)
                    if si==0x134011:
                        f.seek(o+w+8+24);S.add(struct.unpack('<I',f.read(4))[0]);break
                    w+=8+sl
            q+=8+cl
    p+=8+l
print('hash solid perpustakaan:',len(S))
o2,sz2=get('a7539b87');f.seek(o2);d=f.read(sz2)
rng=[];p=0
while p+8<=sz2:
    i,l=struct.unpack('<II',d[p:p+8])
    if l>sz2: break
    rng.append((p,p+8+l,i));p+=8+l
w=struct.unpack('<%dI'%(sz2//4),d[:sz2//4*4])
hits=collections.defaultdict(list)
for k,v in enumerate(w):
    if v in S:
        a=k*4
        for s,e,i in rng:
            if s<=a<e: hits[(s,i)].append(a-s);break
for (s,i),h in sorted(hits.items()):
    dl=collections.Counter(b-a for a,b in zip(h,h[1:]))
    print('+%d %08x hit=%d'%(s,i,len(h)),'awal',h[:4],'jarak',dl.most_common(3))
