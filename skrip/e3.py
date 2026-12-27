import csv,re,struct,os
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='4b91a993'][0]
o=(base[int(r[1])]+int(r[2]))*2048;sz=int(r[3])
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
def hd(p):
    f.seek(o+p);return struct.unpack('<II',f.read(8))
p=0;k=0
while p+8<=sz and k<5:
    i,l=hd(p)
    if l>sz: break
    if i==0x80134000:
        f.seek(o+p+24);nm=re.findall(rb'Scenery_([A-Za-z0-9_]+)',f.read(300))
        if nm and b'CT_RoadA' in nm[0]:
            k+=1;mn=[1e9]*3;mx=[-1e9]*3;ns=0;first=None;q=p+8
            while q+8<=p+8+l:
                ci,cl=hd(q)
                if ci==0x80134010:
                    w=q+8
                    while w+8<=q+8+cl:
                        si,sl=hd(w)
                        if si==0x134011:
                            f.seek(o+w+8);d=f.read(0x40)
                            a=struct.unpack('<3f',d[0x20:0x2c]);b=struct.unpack('<3f',d[0x30:0x3c])
                            mn=[min(x,y) for x,y in zip(mn,a)];mx=[max(x,y) for x,y in zip(mx,b)];ns+=1
                            if first is None:
                                M=struct.unpack('<16f',d[0x40:0x40+64]) if False else None
                        w+=8+sl
                q+=8+cl
            print(k,nm[0].decode()[-24:],'solid',ns,'bbox min',['%.0f'%x for x in mn],'maks',['%.0f'%x for x in mx])
    p+=8+l
