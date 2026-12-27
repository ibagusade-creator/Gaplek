import csv,re,struct,os
E=os.path.expanduser
base={}
for l in open(E('~/mw_list.txt')):
    m=re.search(r'ZZDATA(\d+)\.BIN',l,re.I)
    if m: base[int(m.group(1))]=int(l.split()[1])
r=[x for x in csv.reader(open(E('~/mw_idx.csv'))) if x[0]=='9ae2eea6'][0]
o=(base[int(r[1])]+int(r[2]))*2048
f=open('/storage/emulated/0/MostWanted/NFSBLACKp.iso','rb')
f.seek(o);n=struct.unpack('<II',f.read(8))[1]+8
f.seek(o);d=f.read(n)
def kids(s,e):
    p=s
    while p+8<=e:
        i,z=struct.unpack('<II',d[p:p+8]);yield i,p+8,z;p+=8+z
def tinfo(h):
    p=E('~/tex_766e0f1e/%s.bin'%h)
    if not os.path.exists(p): return 'tdk-ada'
    t=open(p,'rb').read()[-184:]
    return '%dx%d f%02x'%(struct.unpack('<HH',t[68:72])+(t[74],))
for i,s,z in kids(8,n):
    if i!=0x80134010: continue
    ks={}
    for a,b,c in kids(s,s+z): ks.setdefault(a,(b,c))
    hs,hz=ks[0x134011];nm=d[hs+160:hs+hz].split(b'\0')[0].decode('latin1')
    if not any(w in nm for w in ('KIT00_BODY_B','BASE_B')): continue
    a,b=ks[0x134012];T=['%08x'%struct.unpack('<I',d[a+k:a+k+4])[0] for k in range(0,b,8)]
    bs,bz=ks[0x80134100]
    for x,y,c in kids(y_:=0 or bs,bs+bz):
        if x==0x134b02: q,qz=y,c
    off=qz%96;print('==',nm)
    for k in range(qz//96):
        w=struct.unpack('<24I',d[q+off+k*96:q+off+k*96+96]);t=T[w[9]&255]
        print(k,'nidx',w[8]&0xffff,t,tinfo(t))
