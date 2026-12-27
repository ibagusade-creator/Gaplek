import csv,re,struct,os
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
R={r[0]:r for r in csv.reader(open(E('~/mw_idx.csv'))) if len(r)>4}
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
def lst(h):
    r=R[h];o=(base[int(r[1])]+int(r[2]))*2048;sz=int(r[3]);p=0;out=[]
    while p+8<=sz:
        f.seek(o+p);i,l=struct.unpack('<II',f.read(8))
        if l>sz: break
        if i==0x80134000:
            f.seek(o+p+16);i2,l2=struct.unpack('<II',f.read(8));d=f.read(min(l2,700))
            nm=re.findall(rb'[A-Za-z0-9_\\.\-]{8,}',d);nm=nm[0].decode()[:60] if nm else '?'
            q=p+8;e=p+8+l;n=0
            while q+8<=e:
                f.seek(o+q);ci,cl=struct.unpack('<II',f.read(8))
                if ci==0x80134010:n+=1
                q+=8+cl
            out.append((p,l,n,nm))
        p+=8+l
    return out
A=lst('05592894')
for k,(p,l,n,nm) in enumerate(A):print(k,p,l,n,nm)
B=lst('4b91a993');sA={x[3] for x in A}
print('--- arsip14:',len(B),'kontainer; nama beda:',[x[3] for x in B if x[3] not in sA][:10])
