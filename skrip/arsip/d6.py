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
o,sz=get('05592894');S=set();p=0
def hd(o,p):
    f.seek(o+p);return struct.unpack('<II',f.read(8))
while p+8<=sz:
    i,ln=hd(o,p)
    if ln>sz: break
    if i==0x80134000:
        q=p+8;e=p+8+ln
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
    p+=8+ln
S={h for h in S if h>0xFFFF}
o2,sz2=get('a7539b87');f.seek(o2);d=f.read(sz2)
P=460672;L=struct.unpack('<I',d[P+4:P+8])[0];q=P+8;n=0;st=collections.Counter()
while q+8<=P+8+L:
    i,l=struct.unpack('<II',d[q:q+8]);b=d[q+8:q+8+l]
    w=struct.unpack('<%dI'%(l//4),b[:l//4*4]);h=[k*4 for k,v in enumerate(w) if v in S]
    st[l]+=1
    if n<5 or (n<12 and h and l<=60):
        print('len=%d hash_di=%s'%(l,h))
        for k in range(0,l,16):print('  ',b[k:k+16].hex(),['%.2f'%x for x in struct.unpack('<%df'%len(b[k:k+16])//4 if False else '<4f',b[k:k+16].ljust(16,b'\0'))])
        n+=1
    q+=8+l
print('panjang rekaman:',st.most_common(6))
