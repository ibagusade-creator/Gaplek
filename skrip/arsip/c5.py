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
def H(n):
    h=0xFFFFFFFF
    for c in n.upper().encode(): h=(h*33+c)&0xFFFFFFFF
    return h
f.seek(o+602120+8+60+8+396+8);d=f.read(432)
print('34102 header4:',d[:4].hex())
for k in range(4,432-63,64):
    r=d[k:k+64];n=r[:24].split(b'\0')[0].decode('latin1')
    print(n,'H=%08x'%H(n),struct.unpack('<2I',r[24:32]),['%.1f'%x for x in struct.unpack('<8f',r[32:64])])
S={}
q=56
for P in (56,24172,182992,380536,388596,398900,483664,569332,570708,590536):
    i,l=hd(P);t=P+8;e=P+8+l
    while t+8<=e:
        ci,cl=hd(t)
        if ci==0x80134010:
            w=t+8
            while w+8<=t+8+cl:
                si,sl=hd(w)
                if si==0x134011:
                    f.seek(o+w+8);x=f.read(32);S[struct.unpack('<I',x[24:28])[0]]=P;break
                w+=8+sl
        t+=8+cl
print('solid hash dikenal:',len(S))
for n in ('SKYDOME','SKY_SPECULAR','ANM_AIRLINERA_10'):print(n,'%08x'%H(n),H(n) in S)
