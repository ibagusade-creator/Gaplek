import csv,re,os,struct,sys
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
R={x[0]:x for x in csv.reader(open(E('~/mw_idx.csv')))}
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
def find(D,s,e,t):
    while s+8<=e:
        i,l=struct.unpack_from('<II',D,s)
        if i==0: s+=8+l;continue
        if i==t: return s+8,l
        if i&0x80000000:
            r=find(D,s+8,min(e,s+8+l),t)
            if r: return r
        s+=8+l
def jdlz(d):
    n=struct.unpack_from('<I',d,8)[0];o=bytearray();p=16;f1=f2=1
    while len(o)<n and p<len(d):
        if f1==1: f1=d[p]|0x100;p+=1
        if f2==1: f2=d[p]|0x100;p+=1
        if f1&1:
            if f2&1: L=(d[p+1]|((d[p]&0xF0)<<4))+3;t=(d[p]&15)+1
            else: t=(d[p+1]|((d[p]&0xE0)<<3))+17;L=(d[p]&31)+3
            p+=2
            for _ in range(L): o.append(o[-t])
            f2>>=1
        else: o.append(d[p]);p+=1
        f1>>=1
    return bytes(o[:n])
h=sys.argv[1];r=R[h];o=(base[int(r[1])]+int(r[2]))*2048
f.seek(o);D=f.read(int(r[3]))
s,l=find(D,0,len(D),0x33310003);H=D[s:s+l]
s,l=find(D,0,len(D),0x33320002);B=D[s:s+l]
B=B[len(B)-len(B.lstrip(b'\x11')):]
recs=[struct.unpack_from('<6I',H,24*i) for i in range(len(H)//24)]
b0=min(x[1] for x in recs)
od=E('~/tex_'+h);os.makedirs(od,exist_ok=True)
for hh,off,sz,dz,a,b in recs:
    blk=B[off-b0:off-b0+sz];ok='-'
    if blk[:4]==b'JDLZ':
        try:
            out=jdlz(blk);ok=len(out)==dz
            open(od+'/%08x.bin'%hh,'wb').write(out)
        except Exception as e: ok='ERR %s'%e
    print('%08x'%hh,sz,dz,blk[:4],ok)
    if blk[:4]==b'HUFF' and sz<400: print(blk.hex())
