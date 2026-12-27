import csv,re,struct,sys,os,collections
H=sys.argv[1];E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
for r in csv.reader(open(E('~/mw_idx.csv'))):
    if r[0]==H: a,s,sz=int(r[1]),int(r[2]),int(r[3])
off0=(base[a]+s)*2048
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
def hd(p):
    f.seek(off0+p);return struct.unpack('<II',f.read(8))
out=open(E('~/c1_%s.txt'%H),'w');cnt=collections.Counter();pos=0;k=0
while pos+8<=sz:
    i,l=hd(pos);cnt[i]+=1
    if l>sz or (i==0 and l==0 and pos>0): break
    if i==0x80134000:
        q=pos+8;e=pos+8+l;names=[]
        while q+8<=e:
            ci,cl=hd(q)
            if ci==0x80134010:
                w=q+8
                while w+8<=q+8+cl:
                    si,sl=hd(w)
                    if si==0x00134011:
                        f.seek(off0+w+8);d=f.read(0x40)
                        nm=re.findall(rb'[ -~]{3,}',d[:0x20]);bb=struct.unpack('<6f',d[0x20:0x20]+d[0x20:0x38]) if False else struct.unpack('<3f',d[0x20:0x2c])+struct.unpack('<3f',d[0x30:0x3c])
                        names.append((nm[0].decode() if nm else '?',bb));break
                    w+=8+sl
            q+=8+cl
            if cl==0: break
        out.write('#%d +%d len=%d solid=%d\n'%(k,pos,l,len(names)))
        for n,b in names[:6]: out.write('   %s min=%.0f,%.0f,%.0f max=%.0f,%.0f,%.0f\n'%((n,)+tuple(b)))
        k+=1
    pos+=8+l
out.write('HIST '+' '.join('%08x:%d'%x for x in cnt.most_common(12))+'\n');out.close()
