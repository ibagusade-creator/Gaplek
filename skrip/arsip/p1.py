import csv,re,struct,os,zipfile,collections
E=os.path.expanduser
ISO=__import__('os').environ.get('ISO','/storage/emulated/0/MostWanted/NFSBLACKp.iso')
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='4b91a993'][0]
o=(base[int(r[1])]+int(r[2]))*2048;sz=int(r[3])
f=open(ISO,'rb');f.seek(o);A=f.read(sz)
def kids(s,e):
    while s+8<=e:
        i,l=struct.unpack_from('<II',A,s)
        if s+8+l>e: break
        if i: yield i,s+8,l
        s+=8+l
def bh(b):
    h=0xFFFFFFFF
    for c in b.upper(): h=(h*33+c)&0xFFFFFFFF
    return h
ids=(0x34101,0x34102,0x34103,0x34105)
sec=bytearray();rows=[];n=ok=0;cnt=collections.Counter()
for i,s,l in kids(0,len(A)):
    if i==0x80034100:
        n+=1;d={}
        for j,s2,l2 in kids(s,s+l):
            d[j]=d.get(j,b'')+A[s2:s2+l2];cnt[hex(j)]+=1
        for j in ids:
            b=d.get(j,b'');sec+=struct.pack('<I',len(b))+b
    elif i==0x80134000:
        for j,s2,l2 in kids(s,s+l):
            if j!=0x80134010: continue
            for t,s3,l3 in kids(s2,s2+l2):
                if t!=0x134011: continue
                h=A[s3:s3+l3].lstrip(b'\x11')
                v=struct.unpack_from('<I',h,16)[0]
                nm=h[160:].split(b'\0')[0]
                ok+=bh(nm)==v
                rows.append(('%08x'%v,nm.decode('latin1'),s-8,s2-8,l2+8))
with zipfile.ZipFile(E('~/penempatan.zip'),'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    z.writestr('sections.bin',bytes(sec))
    z.writestr('models.csv','hash,nama,kontainer,objek,panjang\n'+''.join(','.join(map(str,x))+'\n' for x in rows))
print('bagian',n,dict(cnt))
print('objek',len(rows),'hash cocok',ok)
