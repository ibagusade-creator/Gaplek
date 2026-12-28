import csv,re,os,struct
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='ed317911'][0]
o=(base[int(r[1])]+int(r[2]))*2048
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
f.seek(o);n=struct.unpack('<II',f.read(8))[1]+8;f.seek(o);D=f.read(n)
def find(s,e,t):
    while s+8<=e:
        i,l=struct.unpack_from('<II',D,s)
        if i==0: s+=8+l;continue
        if i==t: return s+8,l
        if i&0x80000000:
            r=find(s+8,min(e,s+8+l),t)
            if r: return r
        s+=8+l
s,l=find(0,n,0x33310003);H=D[s:s+l]
s,l=find(0,n,0x33320002);B=D[s:s+l];B=B[len(B)-len(B.lstrip(b'\x11')):]
recs=[struct.unpack_from('<6I',H,24*i) for i in range(len(H)//24)]
b0=min(x[1] for x in recs)
for hh,off,sz,dz,a,b in recs:
    d=B[off-b0:off-b0+sz]
    if d[:4]!=b'HUFF':continue
    p=d[16:]
    open(E('~/huff_%08x.bin'%hh),'wb').write(d)
    print('%08x'%hh,'sz',sz,'dz',dz,'tajuk',p[:5].hex(),'BE24',int.from_bytes(p[2:5],'big'),'| 5-21:',p[5:21].hex())
