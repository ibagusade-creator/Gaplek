import csv,re,struct,os
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
for r in csv.reader(open(E('~/mw_idx.csv'))):
    if r[0]=='05592894': a,s=int(r[1]),int(r[2])
o=(base[a]+s)*2048
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
def hd(p):
    f.seek(o+p);return struct.unpack('<II',f.read(8))
p=602120;e=602112+8+1128
while p+8<=e:
    i,l=hd(p)
    if i in(0x34102,0x34105,0x34107):
        f.seek(o+p+8);d=f.read(l);print('%08x len=%d'%(i,l))
        w=36 if i==0x34102 else 32
        for k in range(0,min(l,w*5),w):print(' ',d[k:k+w].hex())
    p+=8+l
print('HASH blok0:')
p=64
i,l=hd(56);q=64;e=56+8+l
hs=[]
while q+8<=e:
    ci,cl=hd(q)
    if ci==0x80134010:
        w=q+8
        while w+8<=q+8+cl:
            si,sl=hd(w)
            if si==0x134011:
                f.seek(o+w+8);d=f.read(32);k=d.find(b'\x16\x00\x00\x00',0,24)
                hs.append('%08x'%struct.unpack('<I',d[k+4:k+8])[0]);break
            w+=8+sl
    q+=8+cl
print(' '.join(hs))
