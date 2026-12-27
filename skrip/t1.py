import csv,re,struct,os,zipfile,collections
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='4b91a993'][0]
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
f.seek((base[int(r[1])]+int(r[2]))*2048);A=f.read(int(r[3]))
def walk(s,e):
    while s+8<=e:
        i,l=struct.unpack_from('<II',A,s)
        if s+8+l>e: break
        if i: yield i,s+8,l
        s+=8+l
pakai=collections.Counter();packs=[];ids=collections.Counter();fmt=collections.Counter()
def pack(s,e,ada,h):
    for i,s2,l in walk(s,e):
        ids[hex(i)]+=1
        if i==0x33310002:
            d=A[s2+l%8:s2+l]
            h.update(struct.unpack_from('<I',d,q)[0] for q in range(0,len(d),8))
        if i==0x33310004:
            d=A[s2+l%124:s2+l]
            for q in range(0,len(d),124): fmt[d[q+74]]+=1
        if i&0x80000000: pack(s2,s2+l,ada,h)
def geo(s,e):
    for i,s2,l in walk(s,e):
        if i==0x134012:
            d=A[s2+l%8:s2+l]
            for q in range(0,len(d),8): pakai[struct.unpack_from('<I',d,q)[0]]+=1
        elif i&0x80000000: geo(s2,s2+l)
for i,s,l in walk(0,len(A)):
    if i==0x80134000: geo(s,s+l)
    elif i==0xb3300000:
        h=set();pack(s,s+l,1,h);packs.append((l+8,s-8,h))
semua=set().union(*[p[2] for p in packs])
ada=[x for x in pakai if x in semua]
print('paket',len(packs),'tekstur unik di paket',len(semua))
print('hash dipakai geometri',len(pakai),'ketemu',len(ada),'pemakaian %.3f'%(sum(pakai[x] for x in ada)/sum(pakai.values())))
print('chunk',dict(ids));print('format',dict(fmt))
tot=0
with zipfile.ZipFile(E('~/tpk.zip'),'w',zipfile.ZIP_DEFLATED) as z:
    for n,(sz,o,h) in enumerate(sorted(packs,key=lambda p:p[0])):
        if 30000<sz<600000 and len(h&set(ada))>=3 and tot+sz<1500000:
            z.writestr('pack%d.bin'%n,A[o:o+sz]);tot+=sz
print('sampel byte',tot)
