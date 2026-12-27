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
o2,sz2=get('a7539b87');f.seek(o2);d=f.read(sz2)
P=1324352;l=struct.unpack('<I',d[P+4:P+8])[0];seg=[struct.unpack('<4f',d[P+8+k:P+24+k]) for k in range(0,l,24)]
xs=[v for s in seg for v in (s[0],s[2])];ys=[v for s in seg for v in (s[1],s[3])]
x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys);W,H=90,45
g=[[' ']*W for _ in range(H)]
for a,b,c,e in seg:
    for t in range(9):
        u=t/8;x=a+(c-a)*u;y=b+(e-b)*u
        g[H-1-int((y-y0)/(y1-y0+1e-9)*H)][int((x-x0)/(x1-x0+1e-9)*W)]='#'
print('\n'.join(''.join(r) for r in g))
o,sz=get('05592894');S=set();p=0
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
S={h for h in S if h>0xFFFF};print('hash solid >0xFFFF:',len(S))
res=[];p=0
while p+8<=sz2:
    i,ln=struct.unpack('<II',d[p:p+8])
    if ln>sz2: break
    h=[a for a in range(p+8,p+8+ln-3,4) if struct.unpack('<I',d[a:a+4])[0] in S]
    if len(h)>3:
        dl=collections.Counter(b-a for a,b in zip(h,h[1:]));res.append((len(h),p,i,ln,dl.most_common(2)))
    p+=8+ln
for x in sorted(res,reverse=True)[:10]:print('hit=%d +%d %08x len=%d jarak %s'%x)
